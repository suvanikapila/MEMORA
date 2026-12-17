import base64
import re
import unicodedata

from html import unescape
from datetime import datetime, timedelta, timezone     
from urllib.parse import quote

import httpx

from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from backend.app.services.google_oauth_service import (
    google_oauth_service,
)


class GoogleDataError(RuntimeError):
    pass


class GoogleNotFound(GoogleDataError):
    pass


class GoogleDataService:

    def fetch_calendar_range(
        self,
        db: Session,
        user_id: int,
        start: datetime,
        end: datetime,
        limit: int = 500,
    ):
        token = google_oauth_service.get_valid_access_token(
            db, user_id
        )

        events = []
        page_token = None
        pages = 0

        while len(events) < limit and pages < 20:

            params = {
                "timeMin": start.isoformat(),
                "timeMax": end.isoformat(),
                "timeZone": "Asia/Kolkata",
                "singleEvents": "true",
                "orderBy": "startTime",
                "showDeleted": "false",
                "maxResults": min(limit - len(events), 100),
            }

            if page_token:
                params["pageToken"] = page_token

            data = self.request(
                f"{self.CALENDAR_URL}/calendars/primary/events",
                token,
                params=params,
            )

            pages += 1

            for event in data.get("items", []):

                if event.get("status") == "cancelled":
                    continue

                event_type = event.get("eventType", "default")

                can_modify = (
                    event_type == "default"
                    and not event.get("locked", False)
                    and event.get("organizer", {}).get("self", False)
                )

                events.append({
                    "external_id": event["id"],
                    "title": event.get("summary", "Untitled event"),
                    "description": event.get("description", ""),
                    "start": event.get("start", {}),
                    "end": event.get("end", {}),
                    "location": event.get("location", ""),
                    "status": event.get("status"),
                    "source": "calendar",
                    "event_type": event_type,
                    "can_modify": can_modify,
                    "recurring_event_id": event.get("recurringEventId"),
                })

            page_token = data.get("nextPageToken")

            if not page_token:
                break

        return {
            "events": events[:limit],
            "count": len(events[:limit]),
            "truncated": bool(page_token) or len(events) > limit,
        }

    GMAIL_URL = (
        "https://gmail.googleapis.com/gmail/v1/users/me"
    )

    CALENDAR_URL = (
        "https://www.googleapis.com/calendar/v3"       
    )

    TASKS_URL = (
        "https://tasks.googleapis.com/tasks/v1"        
    )

    # ==========================================       
    # GOOGLE API REQUEST
    # ==========================================       

    def request(self, url, token, params=None):        

        try:

            response = httpx.get(
                url,
                headers={
                    "Authorization": f"Bearer {token}" 
                },
                params=params,
                timeout=30.0,
            )

            if response.status_code == 404:
                raise GoogleNotFound("Google resource not found")

            if response.status_code == 401:
                raise GoogleDataError(
                    "Google authorization expired"     
                )

            if response.status_code == 403:
                raise GoogleDataError(
                    "Google permission denied"
                )

            if response.status_code == 429:
                raise GoogleDataError(
                    "Google API rate limit reached"    
                )

            response.raise_for_status()

            return response.json()

        except (httpx.HTTPError, ValueError):

            raise GoogleDataError(
                "Google API request failed"
            ) from None

    # ==========================================       
    # BASE64 DECODING
    # ==========================================       

    @staticmethod
    def decode_body(data):

        if not data:
            return ""

        try:

            padded = data + "=" * (-len(data) % 4)     

            return base64.urlsafe_b64decode(
                padded
            ).decode("utf-8", errors="replace")        

        except (ValueError, TypeError):
            return ""

    # ==========================================       
    # EMAIL TEXT NORMALIZATION
    # ==========================================       

    @staticmethod
    def normalize_text(text):

        if not text:
            return ""

        text = unescape(text)

        text = unicodedata.normalize(
            "NFKC",
            text,
        )

        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Remove invisible formatting characters.      
        text = "".join(
            char
            for char in text
            if unicodedata.category(char) != "Cf"      
        )

        # Normalize horizontal whitespace.
        text = re.sub(
            r"[^\S\n]+",
            " ",
            text,
        )

        # Remove unnecessary indentation.
        text = re.sub(
            r"\n[ \t]+",
            "\n",
            text,
        )

        # Remove excessive blank lines.
        text = re.sub(
            r"\n{3,}",
            "\n\n",
            text,
        )

        return text.strip()

    # ==========================================       
    # HTML TO TEXT CONVERSION
    # ==========================================       

    @staticmethod
    def html_to_text(html_content):

        if not html_content:
            return ""

        soup = BeautifulSoup(
            html_content,
            "html.parser",
        )

        # Remove non-content HTML elements.
        for tag in soup.find_all([
            "script",
            "style",
            "head",
            "noscript",
            "svg",
            "iframe",
        ]):
            tag.decompose()

        return soup.get_text(
            separator="\n",
            strip=True,
        )

    # ==========================================       
    # PLACEHOLDER DETECTION
    # ==========================================       

    def is_placeholder(self, text):

        normalized = (
            self.normalize_text(text)
            .casefold()
            .strip(".!")
        )

        placeholders = {
            "",
            "please enable html",
            "please enable html to view this email",   
            "this email requires html",
            "view this email in your browser",
            "please view this email in html",
        }

        return normalized in placeholders

    # ==========================================       
    # MIME EMAIL BODY EXTRACTION
    # ==========================================       

    def extract_body(self, payload):

        mime_type = payload.get(
            "mimeType", ""
        ).lower()

        # Ignore file attachments.
        if payload.get("filename"):
            return ""

        # Plain-text email.
        if mime_type == "text/plain":

            raw = self.decode_body(
                payload.get("body", {}).get("data")    
            )

            return self.normalize_text(raw)

        # HTML email.
        if mime_type == "text/html":

            raw = self.decode_body(
                payload.get("body", {}).get("data")    
            )

            return self.normalize_text(
                self.html_to_text(raw)
            )

        parts = payload.get("parts", [])

        # Alternative representations of the same body.
        if mime_type == "multipart/alternative":       

            plain_candidates = []
            other_candidates = []

            for part in parts:

                text = self.extract_body(part)

                if self.is_placeholder(text):
                    continue

                if part.get("mimeType", "").lower() == "text/plain":
                    plain_candidates.append(text)      

                else:
                    other_candidates.append(text)      

            # Prefer meaningful plain text.
            if plain_candidates:

                return max(
                    plain_candidates,
                    key=len,
                )

            # Fall back to HTML-derived text.
            if other_candidates:

                return max(
                    other_candidates,
                    key=len,
                )

            return ""

        # Recursively process nested MIME parts.       
        bodies = []

        for part in parts:

            text = self.extract_body(part)

            if not self.is_placeholder(text):

                if text not in bodies:
                    bodies.append(text)

        return self.normalize_text(
            "\n\n".join(bodies)
        )

    # ==========================================       
    # GMAIL EMAIL RETRIEVAL
    # ==========================================       

    def fetch_emails(
        self,
        db: Session,
        user_id: int,
        limit: int = 20,
    ):

        token = (
            google_oauth_service.get_valid_access_token(
                db,
                user_id,
            )
        )

        data = self.request(
            f"{self.GMAIL_URL}/messages",
            token,
            params={
                "maxResults": limit,
                "labelIds": "INBOX",
            },
        )

        return self.fetch_message_ids(token, [m["id"] for m in data.get("messages", [])])

    def fetch_message(self, token, message_id):
        detail = self.request(
            f"{self.GMAIL_URL}/messages/{message_id}", token,
            params={"format": "full"},
        )
        if "INBOX" not in detail.get("labelIds", []):
            return None
        payload = detail.get("payload", {})        

        headers = {
            item["name"].lower(): item["value"]    
            for item in payload.get("headers", []) 
        }

        # Extract meaningful plain-text or HTML body.
        body = self.extract_body(payload)

        # Use Gmail snippet when body is unavailable.
        if self.is_placeholder(body):

            body = self.normalize_text(
                detail.get("snippet", "")
            )

        timestamp = detail.get("internalDate")     

        received_at = (
            datetime.fromtimestamp(
                int(timestamp) / 1000,
                tz=timezone.utc,
            ).isoformat()
            if timestamp
            else None
        )

        return {
            "external_id": message_id,
            "thread_id": detail.get("threadId"),   
            "title": headers.get(
                "subject",
                "Untitled email",
            ),
            "sender": headers.get("from", ""),     
            "received_at": received_at,
            "content": body,
            "source": "email",
        }


    def fetch_message_ids(self, token, ids):
        emails = []
        for message_id in dict.fromkeys(ids):
            try:
                item = self.fetch_message(token, message_id)
            except GoogleNotFound:
                # Message was removed before retrieval.
                continue
            if item is not None:
                emails.append(item)
        return emails

    def fetch_email_changes(self, db, user_id, history_id,
                            last_synced_at, limit=20):
        token = google_oauth_service.get_valid_access_token(db, user_id)
        if history_id:
            try:
                ids = []
                params = {"startHistoryId": history_id, "maxResults": 500,
                          "historyTypes": ["messageAdded", "labelAdded"]}
                while True:
                    page = self.request(f"{self.GMAIL_URL}/history", token, params=params)
                    for record in page.get("history", []):
                        for entry in record.get("messagesAdded", []):
                            ids.append(entry["message"]["id"])
                        for entry in record.get("labelsAdded", []):
                            if "INBOX" in entry.get("labelIds", []):
                                ids.append(entry["message"]["id"])
                    next_page = page.get("nextPageToken")
                    if not next_page:
                        checkpoint = page["historyId"]
                        break
                    params["pageToken"] = next_page
            except GoogleNotFound:
                pass  # Expired history: recover using inbox listing.
            else:
                return self.fetch_message_ids(token, ids), checkpoint

        # Capture checkpoint BEFORE listing, so concurrent arrivals can be replayed.
        checkpoint = self.request(f"{self.GMAIL_URL}/profile", token)["historyId"]
        ids = []
        params = {"labelIds": "INBOX", "maxResults": min(max(limit, 1), 500)}
        if last_synced_at is not None:
            # Overlap one day to tolerate timestamp boundaries.
            after = int((last_synced_at - timedelta(days=1)).timestamp())
            params["q"] = f"after:{after}"
        while True:
            page = self.request(f"{self.GMAIL_URL}/messages", token, params=params)
            ids.extend(m["id"] for m in page.get("messages", []))
            if last_synced_at is None and len(ids) >= limit:
                ids = ids[:limit]
                break
            next_page = page.get("nextPageToken")
            if not next_page:
                break
            params["pageToken"] = next_page
        return self.fetch_message_ids(token, ids), checkpoint

    # ==========================================       
    # GOOGLE CALENDAR RETRIEVAL
    # ==========================================       
        def fetch_calendar_range(
        self,
        db: Session,
        user_id: int,
        start: datetime,
        end: datetime,
        limit: int = 500,
    ):

         token = (
            google_oauth_service.get_valid_access_token(
                db,
                user_id,
            )
        )

        events = []
        page_token = None
        pages = 0
        max_pages = 20

        while len(events) < limit and pages < max_pages:

            params = {
                "timeMin": start.isoformat(),
                "timeMax": end.isoformat(),
                "timeZone": "Asia/Kolkata",
                "singleEvents": "true",
                "orderBy": "startTime",
                "showDeleted": "false",
                "maxResults": min(
                    limit - len(events),
                    100,
                ),
            }

            if page_token:
                params["pageToken"] = page_token

            data = self.request(
                f"{self.CALENDAR_URL}/calendars/primary/events",
                token,
                params=params,
            )

            pages += 1

            for event in data.get("items", []):

                if event.get("status") == "cancelled":
                    continue

                event_type = event.get(
                    "eventType",
                    "default",
                )

                can_modify = (
                    event_type == "default"
                    and not event.get("locked", False)
                    and event.get(
                        "organizer", {}
                    ).get("self", False)
                )

                events.append({
                    "external_id": event["id"],

                    "title": event.get(
                        "summary",
                        "Untitled event",
                    ),

                    "description": event.get(
                        "description",
                        "",
                    ),

                    "start": event.get("start", {}),

                    "end": event.get("end", {}),

                    "location": event.get(
                        "location",
                        "",
                    ),

                    "status": event.get("status"),

                    "source": "calendar",

                    "event_type": event_type,

                    "can_modify": can_modify,

                    "recurring_event_id": event.get(
                        "recurringEventId"
                    ),
                })

            page_token = data.get("nextPageToken")

            if not page_token:
                break

        return {
            "events": events[:limit],
            "count": len(events[:limit]),
            "truncated": (
                bool(page_token)
                or len(events) > limit
            ),
        }
    def fetch_calendar_events(
        self,
        db: Session,
        user_id: int,
        days: int = 30,
        limit: int = 50,
    ):

        token = (
            google_oauth_service.get_valid_access_token(
                db,
                user_id,
            )
        )

        now = datetime.now(timezone.utc)

        data = self.request(
            f"{self.CALENDAR_URL}/calendars/primary/events",
            token,
            params={
                "timeMin": now.isoformat(),
                "timeMax": (
                    now + timedelta(days=days)
                ).isoformat(),
                "singleEvents": "true",
                "orderBy": "startTime",
                "maxResults": limit,
            },
        )

        events = []

        for event in data.get("items", []):

            if event.get("status") == "cancelled":     
                continue

            events.append({
                "external_id": event["id"],
                "title": event.get(
                    "summary",
                    "Untitled event",
                ),
                "description": event.get(
                    "description",
                    "",
                ),
                "start": event.get("start", {}),       
                "end": event.get("end", {}),
                "location": event.get("location", ""), 
                "status": event.get("status"),
                "source": "calendar",
            })

        return events

    # ==========================================       
    # GOOGLE TASKS RETRIEVAL
    # ==========================================       
        def fetch_calendar_range(
        self,
        db: Session,
        user_id: int,
        start,
        end,
        limit: int = 500,
    ):

         token = (
            google_oauth_service.get_valid_access_token(
                db,
                user_id,
            )
        )

        events = []

        page_token = None

        seen_tokens = set()

        truncated = False

        for _ in range(20):

            params = {

                "timeMin": start.isoformat(),

                "timeMax": end.isoformat(),

                "timeZone": "Asia/Kolkata",

                "singleEvents": "true",

                "orderBy": "startTime",

                "showDeleted": "false",

                "maxResults": min(
                    100,
                    limit - len(events)
                ),
            }

            if page_token:

                params["pageToken"] = page_token

            data = self.request(

                f"{self.CALENDAR_URL}/calendars/primary/events",

                token,

                params=params,
            )

            for event in data.get("items", []):

                if event.get("status") == "cancelled":

                    continue

                event_type = event.get(
                    "eventType",
                    "default"
                )

                can_modify = (

                    event_type == "default"

                    and not event.get("locked", False)

                    and event.get(
                        "organizer",
                        {}
                    ).get("self", False)
                )

                events.append({

                    "external_id": event["id"],

                    "title": event.get(
                        "summary",
                        "Untitled event",
                    ),

                    "description": event.get(
                        "description",
                        "",
                    ),

                    "start": event.get("start", {}),

                    "end": event.get("end", {}),

                    "location": event.get(
                        "location",
                        ""
                    ),

                    "status": event.get("status"),

                    "source": "calendar",

                    "event_type": event_type,

                    "can_modify": can_modify,

                    "recurring_event_id": event.get(
                        "recurringEventId"
                    ),
                })

            page_token = data.get("nextPageToken")

            if len(events) >= limit:

                truncated = (
                    bool(page_token) or
                    len(events) > limit
                )

                break

            if not page_token:

                break

            if page_token in seen_tokens:

                truncated = True

                break

            seen_tokens.add(page_token)

        else:

            truncated = bool(page_token)

        return {

            "events": events[:limit],

            "truncated": truncated,
        }

    def fetch_tasks(
        self,
        db: Session,
        user_id: int,
        limit: int = 50,
        include_completed: bool = False,
    ):

        token = (
            google_oauth_service.get_valid_access_token(
                db,
                user_id,
            )
        )

        tasks = []
        list_page = None

        while len(tasks) < limit:

            params = {
                "maxResults": 100,
            }

            if list_page:
                params["pageToken"] = list_page        

            lists = self.request(
                f"{self.TASKS_URL}/users/@me/lists",   
                token,
                params=params,
            )

            for task_list in lists.get("items", []):   

                task_page = None

                task_list_id = quote(
                    task_list["id"],
                    safe="",
                )

                while len(tasks) < limit:

                    params = {
                        "maxResults": min(
                            limit - len(tasks),        
                            100,
                        ),
                        "showCompleted": (
                            "true" if include_completed else "false"
                        ),      
                        "showDeleted": "false",        
                    }
                    if include_completed:
                        params["showHidden"] = "true"

                    if task_page:
                        params["pageToken"] = task_page

                    data = self.request(
                        f"{self.TASKS_URL}/lists/"     
                        f"{task_list_id}/tasks",       
                        token,
                        params=params,
                    )

                    for task in data.get("items", []): 

                        tasks.append({
                            "external_id": task["id"], 
                            "task_list_id": task_list["id"],
                            "task_list": task_list.get(
                                "title"
                            ),
                            "title": task.get("title", ""),
                            "content": task.get("notes", ""),
                            "due": task.get("due"),    
                            "status": task.get("status"),
                            "updated_at": task.get("updated"),
                            "source": "task",
                        })

                    task_page = data.get(
                        "nextPageToken"
                    )

                    if not task_page:
                        break

                if len(tasks) >= limit:
                    break

            list_page = lists.get(
                "nextPageToken"
            )

            if not list_page:
                break

        return tasks[:limit]


# ==========================================
# SERVICE INSTANCE
# ==========================================

google_data_service = GoogleDataService()
