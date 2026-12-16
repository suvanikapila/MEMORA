from sqlalchemy.orm import Session

from backend.app.models.user import User

from backend.app.api.agent import run_agent

from backend.app.schemas.agent import (
    AgentRequest,
    AgentResponse,
)

from backend.app.schemas.rag import (
    RAGRequest,
    RAGResponse,
)

from backend.app.schemas.memory import (
    SemanticSearchRequest,
    SemanticSearchResponse,
)

from backend.app.schemas.conversation import (
    ConversationMessageRequest,
)

from backend.app.services.rag_service import (
    rag_service,
)

from backend.app.services.search_service import (
    search_service,
)


class ConversationEngine:

    # ==========================================
    # CONTEXTUAL AGENT MODE
    # ==========================================

    def run_agent(

        self,

        current_user: User,

        request: ConversationMessageRequest,

        history: list[dict],
    ) -> dict:

        agent_request = AgentRequest(

            message=request.message,

            allow_external_processing=(
                request.allow_external_processing
            ),
        )

        raw_result = run_agent(

            request=agent_request,

            current_user=current_user,

            history=history,
        )

        result = AgentResponse.model_validate(

            raw_result

        ).model_dump(mode="json")

        failed = (

            result["status"] == "failed"

            or bool(result.get("error"))
        )

        return {

            "content": (
                result.get("response")
                or "No response generated."
            ),

            "status": (
                "failed"
                if failed
                else "completed"
            ),

            "result": {

                "mode": "agent",

                "data": result,
            },

            "error": result.get("error"),
        }


    # ==========================================
    # CONTEXTUAL RAG MODE
    # ==========================================

    def run_rag(

        self,

        db: Session,

        user_id: int,

        request: ConversationMessageRequest,

        history: list[dict],
    ) -> dict:

        rag_request = RAGRequest(

            question=request.message,

            top_k=request.top_k,

            min_similarity=request.min_similarity,

            source=request.source,

            history=history,

            retrieval_mode=request.retrieval_mode,

            use_reranking=request.use_reranking,

            allow_external_processing=(
                request.allow_external_processing
            ),
        )

        raw_result = rag_service.answer(

            db=db,

            user_id=user_id,

            question=rag_request.question,

            top_k=rag_request.top_k,

            min_similarity=(
                rag_request.min_similarity
            ),

            source=rag_request.source,

            history=[

                message.model_dump()

                for message in rag_request.history
            ],

            retrieval_mode=(
                rag_request.retrieval_mode
            ),

            use_reranking=(
                rag_request.use_reranking
            ),

            allow_external_processing=(
                rag_request.allow_external_processing
            ),
        )

        result = RAGResponse.model_validate(

            raw_result

        ).model_dump(mode="json")

        return {

            "content": (
                result.get("answer")
                or "No answer generated."
            ),

            "status": (
                "failed"
                if result["status"] == "failed"
                else "completed"
            ),

            "result": {

                "mode": "rag",

                "data": result,
            },

            "error": result.get("error"),
        }


    # ==========================================
    # SEMANTIC SEARCH MODE
    # ==========================================

    def run_semantic(

        self,

        db: Session,

        user_id: int,

        request: ConversationMessageRequest,
    ) -> dict:

        search_request = SemanticSearchRequest(

            query=request.message,

            top_k=request.top_k,

            min_similarity=request.min_similarity,

            source=request.source,

            allow_external_processing=(
                request.allow_external_processing
            ),
        )

        raw_result = search_service.search(

            db=db,

            user_id=user_id,

            query=search_request.query,

            top_k=search_request.top_k,

            min_similarity=(
                search_request.min_similarity
            ),

            source=search_request.source,

            allow_external_processing=(
                search_request.allow_external_processing
            ),
        )

        result = SemanticSearchResponse.model_validate(

            raw_result

        ).model_dump(mode="json")

        count = result.get("count", 0)

        if result["status"] == "failed":

            content = (
                "MEMORA could not complete "
                "the semantic search."
            )

        elif count == 0:

            content = (
                "I couldn't find relevant memories. "
                "Try changing your query or "
                "retrieval settings."
            )

        elif count == 1:

            content = (
                "Here is the relevant information "
                "from your memories."
            )

        else:

            content = (
                f"I found {count} relevant memory "
                "chunks. Here are the matching results."
            )

        return {

            "content": content,

            "status": (
                "failed"
                if result["status"] == "failed"
                else "completed"
            ),

            "result": {

                "mode": "semantic",

                "data": result,
            },

            "error": result.get("error"),
        }


    # ==========================================
    # MODE DISPATCHER
    # ==========================================

    def process(

        self,

        db: Session,

        current_user: User,

        mode: str,

        request: ConversationMessageRequest,

        history: list[dict],
    ) -> dict:

        if mode == "agent":

            return self.run_agent(

                current_user=current_user,

                request=request,

                history=history,
            )

        if mode == "rag":

            return self.run_rag(

                db=db,

                user_id=current_user.user_id,

                request=request,

                history=history,
            )

        if mode == "semantic":

            return self.run_semantic(

                db=db,

                user_id=current_user.user_id,

                request=request,
            )

        raise ValueError(
            "Unsupported conversation mode"
        )


conversation_engine = ConversationEngine()