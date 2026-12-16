import asyncio
import json
import logging
import time

from uuid import UUID

from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder

from backend.app.database import SessionLocal
from backend.app.models.user import User

from backend.app.schemas.conversation import (
    ConversationMessageRequest,
    ConversationTurnResponse,
)

from backend.app.services.conversation_service import (
    conversation_service,
)

from backend.app.utils.stream_context import (
    StreamBuffer,
    bind_stream_buffer,
)


logger = logging.getLogger(
    "memora.conversation.stream"
)


class ConversationStreamService:

    HEARTBEAT_SECONDS = 5

    MAX_ACTIVE_STREAMS = 4

    UPDATE_INTERVAL_SECONDS = 0.05


    def __init__(self):

        self.active_tasks = set()


    # SSE EVENT ENCODING

    @staticmethod
    def encode_event(event, data):

        payload = json.dumps(

            jsonable_encoder(data),

            ensure_ascii=False,

            allow_nan=False,

            separators=(",", ":"),
        )

        return (
            f"event: {event}\n"
            f"data: {payload}\n\n"
        )


    # EXISTING CONVERSATION PIPELINE

    @staticmethod
    def process_turn(

        user_id: int,

        conversation_id: UUID,

        request: ConversationMessageRequest,
    ):

        with SessionLocal() as db:

            current_user = db.get(
                User,
                user_id,
            )

            if (
                current_user is None
                or not current_user.is_active
            ):

                raise HTTPException(

                    status_code=401,

                    detail="Authentication required",
                )

            response = conversation_service.send_message(

                db=db,

                current_user=current_user,

                conversation_id=conversation_id,

                request=request,
            )

            return ConversationTurnResponse.model_validate(

                response

            ).model_dump(mode="json")


    # WORKER LIFECYCLE

    def on_task_finished(self, task):

        self.active_tasks.discard(task)

        if task.cancelled():

            return

        error = task.exception()

        if error is not None:

            logger.warning(

                "Stream worker finished with error | "
                "error_type=%s",

                type(error).__name__,
            )


    # STREAMING PIPELINE

    async def stream(

        self,

        user_id: int,

        conversation_id: UUID,

        request: ConversationMessageRequest,
    ):

        started = time.perf_counter()


        # CONSENT GATE

        if request.allow_external_processing is not True:

            yield self.encode_event(

                "error",

                {
                    "code": "consent_required",

                    "status_code": 403,

                    "message": (
                        "External AI processing "
                        "consent is required."
                    ),
                },
            )

            return


        # IDEMPOTENCY GATE

        if request.request_id is None:

            yield self.encode_event(

                "error",

                {
                    "code": "request_id_required",

                    "status_code": 422,

                    "message": (
                        "A request ID is required "
                        "for streaming."
                    ),
                },
            )

            return


        # CAPACITY PROTECTION

        if len(self.active_tasks) >= self.MAX_ACTIVE_STREAMS:

            yield self.encode_event(

                "error",

                {
                    "code": "stream_capacity_reached",

                    "status_code": 503,

                    "message": (
                        "MEMORA is currently busy. "
                        "Please retry shortly."
                    ),
                },
            )

            return


        # ISOLATED RESPONSE BUFFER

        buffer = StreamBuffer()


        def run_worker():

            with bind_stream_buffer(buffer):

                return self.process_turn(

                    user_id,

                    conversation_id,

                    request,
                )


        task = asyncio.create_task(
            asyncio.to_thread(run_worker)
        )

        self.active_tasks.add(task)

        task.add_done_callback(
            self.on_task_finished
        )


        last_version = 0

        first_preview_ms = None

        last_heartbeat = time.perf_counter()


        try:

            # IMMEDIATE ACKNOWLEDGEMENT

            yield self.encode_event(

                "processing",

                {
                    "stage": "processing_request",

                    "message": (
                        "MEMORA is processing your request."
                    ),

                    "elapsed_ms": 0,
                },
            )


            while True:

                # Wait briefly without cancelling the
                # worker if the client disconnects.

                await asyncio.wait(

                    {task},

                    timeout=min(

                        self.UPDATE_INTERVAL_SECONDS,

                        self.HEARTBEAT_SECONDS,
                    ),
                )


                now = time.perf_counter()

                elapsed_ms = round(
                    (now - started) * 1000
                )


                # READ ACTUAL GENERATED OUTPUT

                version, text = buffer.snapshot()


                if version != last_version:

                    last_version = version


                    if first_preview_ms is None:

                        first_preview_ms = elapsed_ms

                        logger.info(

                            "First response preview | "
                            "elapsed_ms=%s",

                            first_preview_ms,
                        )


                    yield self.encode_event(

                        "preview",

                        {
                            "content": text,

                            "sequence": version,

                            "elapsed_ms": elapsed_ms,

                            "provisional": True,
                        },
                    )


                # AUTHORITATIVE WORKER COMPLETION

                if task.done():

                    result = task.result()

                    break


                # CONNECTION HEARTBEAT

                if (
                    now - last_heartbeat
                    >= self.HEARTBEAT_SECONDS
                ):

                    last_heartbeat = now

                    yield self.encode_event(

                        "heartbeat",

                        {
                            "elapsed_ms": elapsed_ms,
                        },
                    )


            elapsed_ms = round(

                (
                    time.perf_counter()
                    - started
                ) * 1000
            )


            # The existing pipeline has already
            # finalized the database message.

            yield self.encode_event(

                "final",

                {
                    "turn": result,

                    "elapsed_ms": elapsed_ms,

                    "first_preview_ms": first_preview_ms,
                },
            )


            logger.info(

                "Conversation stream completed | "
                "first_preview_ms=%s | "
                "elapsed_ms=%s",

                first_preview_ms,

                elapsed_ms,
            )


        except HTTPException as exc:

            message = (

                exc.detail

                if isinstance(exc.detail, str)
                and exc.status_code < 500

                else (
                    "MEMORA could not complete the request."
                )
            )

            yield self.encode_event(

                "error",

                {
                    "code": "request_failed",

                    "status_code": exc.status_code,

                    "message": message,
                },
            )


        except asyncio.CancelledError:

            logger.info(
                "Conversation stream disconnected"
            )

            # Client disconnection does not terminate
            # the persistent server-side request.

            raise


        except Exception as exc:

            logger.exception(

                "Conversation stream failed | "
                "error_type=%s",

                type(exc).__name__,
            )

            yield self.encode_event(

                "error",

                {
                    "code": "stream_failed",

                    "status_code": 500,

                    "message": (
                        "MEMORA could not complete "
                        "the streaming request."
                    ),
                },
            )


conversation_stream_service = (
    ConversationStreamService()
)