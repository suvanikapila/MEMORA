
import logging
import json

from datetime import datetime
from zoneinfo import ZoneInfo

from google.genai import types

from backend.app.database import SessionLocal
from backend.app.services.rag_service import rag_service
from backend.app.services.llm_service import llm_service
from backend.app.agents.state import AgentState
from backend.app.utils.gemini_retry import generate_with_retry

logger = logging.getLogger("memora.agent.tools")


class AgentTools:

    @staticmethod
    def consent_required():
        return {
            "status": "consent_required",
            "response": (
                "External AI processing requires your permission."
            ),
            "error": None
        }

    @staticmethod
    def failure(tool_name):
        return {
            "status": "failed",
            "response": f"The {tool_name} tool could not complete your request.",
            "error": "tool_execution_failed"
        }

    # Tool 1: Personal memory retrieval

    def recall(self, state: AgentState):

        if not state.get("allow_external_processing", False):
            return self.consent_required()

        db = SessionLocal()

        try:
            result = rag_service.answer(
                db=db,
                user_id=state["user_id"],
                question=state["message"],
                top_k=5,
                min_similarity=0.65,
                allow_external_processing=True,
                retrieval_mode="hybrid",
                use_reranking=True
            )

            if hasattr(result, "model_dump"):
                result = result.model_dump(mode="json")

            status = result.get("status", "failed")

            return {
                "status": (
                    "completed" if status == "answered"
                    else status
                ),
                "response": (
                    result.get("answer")
                    or "No supported answer was found in your memory."
                ),
                "tool_result": result,
                "error": result.get("error")
            }

        except Exception as exc:

            logger.error(
                "Recall tool failed | error_type=%s",
                type(exc).__name__
            )

            return self.failure("recall")

        finally:
            db.close()

    # Tool 2: Structured information extraction

    def extract(self, state: AgentState):

        if not state.get("allow_external_processing", False):
            return self.consent_required()

        try:
            reference_date = datetime.now(
                ZoneInfo("Asia/Kolkata")
            ).date()

            result = llm_service.extract(
                title="Agent information extraction",
                content=state["message"],
                reference_date=reference_date,
                allow_external_processing=True
            )

            if hasattr(result, "model_dump"):
                result = result.model_dump(mode="json")

            status = result.get("status", "failed")

            data = result.get("data")

            if hasattr(data, "model_dump"):
                data = data.model_dump(mode="json")

            return {
                "status": (
                    "completed" if status == "extracted"
                    else status
                ),
                "response": (
                    json.dumps(
                        data,
                        indent=2,
                        ensure_ascii=False,
                        default=str
                    )
                    if data is not None
                    else "Information extraction could not be completed."
                ),
                "tool_result": result,
                "error": result.get("error")
            }

        except Exception as exc:

            logger.error(
                "Extraction tool failed | error_type=%s",
                type(exc).__name__
            )

            return self.failure("extraction")

    # Tool 3: General AI response

    def general(self, state: AgentState):

        if not state.get("allow_external_processing", False):
            return self.consent_required()

        try:
            rag_service.initialize()

            client = rag_service.client

            result = generate_with_retry(
                client=client,
                model=rag_service.model,
                contents=state["message"],
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "You are MEMORA, a personal AI assistant. "
                        "Answer general knowledge questions clearly. "
                        "You do not have access to personal memory "
                        "in this mode. Never claim to have executed "
                        "an external action. If uncertain, say so."
                    ),
                    temperature=0.3,
                    max_output_tokens=1000
                )
            )

            if not result.text:
                return self.failure("general response")

            return {
                "status": "completed",
                "response": result.text,
                "error": None
            }

        except Exception as exc:

            logger.error(
                "General tool failed | error_type=%s",
                type(exc).__name__
            )

            return self.failure("general response")

    # Controlled tool registry

    def execute(self, state: AgentState):

        registry = {
            "rag_service": self.recall,
            "llm_service": self.extract,
            "general_response": self.general
        }

        selected_tool = state.get("selected_tool")

        tool = registry.get(selected_tool)

        if tool is None:
            return {
                "status": "unsupported",
                "response": "The selected tool is not available for execution.",
                "error": "unsupported_tool"
            }

        logger.info(
            "Executing agent tool | tool=%s",
            selected_tool
        )

        return tool(state)


agent_tools = AgentTools()
