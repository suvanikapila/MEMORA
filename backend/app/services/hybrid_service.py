import time

from backend.app.services.search_service import search_service
from backend.app.services.lexical_service import lexical_service
from backend.app.services.reranking_service import reranking_service


class HybridService:

    RRF_K = 60

    CANDIDATE_LIMIT = 20

    @classmethod
    def fuse(cls, semantic, lexical):

        combined = {}

        rankings = [
            ("semantic", semantic),
            ("lexical", lexical),
        ]

        for method, results in rankings:

            for rank, item in enumerate(
                results,
                start=1,
            ):

                chunk_id = item["chunk_id"]

                if chunk_id not in combined:

                    combined[chunk_id] = {
                        **item,
                        "similarity": None,
                        "rrf_score": 0.0,
                        "semantic_rank": None,
                        "lexical_rank": None,
                    }

                entry = combined[chunk_id]

                entry["rrf_score"] += (
                    1 / (cls.RRF_K + rank)
                )

                entry[f"{method}_rank"] = rank

                if method == "semantic":

                    entry["similarity"] = (
                        item["similarity"]
                    )

                if method == "lexical":

                    entry["lexical_score"] = (
                        item["lexical_score"]
                    )

        return sorted(
            combined.values(),
            key=lambda item: (
                -item["rrf_score"],
                item["chunk_id"],
            ),
        )

    def search(
        self,
        db,
        user_id,
        query,
        top_k=5,
        min_similarity=0.65,
        source=None,
        allow_external_processing=False,
        use_reranking=True,
    ):

        started = time.perf_counter()

        result = {
            "status": "failed",
            "query": query,
            "results": [],
            "count": 0,
            "semantic_count": 0,
            "lexical_count": 0,
            "reranking_applied": False,
            "total_latency_ms": None,
            "error": None,
        }

        try:

            if not allow_external_processing:

                result["error"] = (
                    "External processing not authorized."
                )

                return result

            if not query.strip() or not 1 <= top_k <= 20:

                result["error"] = (
                    "Invalid query or top_k."
                )

                return result

            semantic = search_service.search(
                db=db,
                user_id=user_id,
                query=query,
                top_k=self.CANDIDATE_LIMIT,
                min_similarity=min_similarity,
                source=source,
                allow_external_processing=True,
            )

            if semantic["status"] == "failed":

                result["error"] = semantic["error"]

                return result

            lexical = lexical_service.search(
                db=db,
                user_id=user_id,
                query=query,
                top_k=self.CANDIDATE_LIMIT,
                source=source,
            )

            result["semantic_count"] = len(
                semantic["results"]
            )

            result["lexical_count"] = len(
                lexical
            )

            candidates = self.fuse(
                semantic["results"],
                lexical,
            )[:self.CANDIDATE_LIMIT]

            db.rollback()

            if use_reranking:

                candidates = reranking_service.rerank(
                    query=query,
                    candidates=candidates,
                    top_k=top_k,
                )

                result["reranking_applied"] = (
                    bool(candidates)
                    and all(
                        "rerank_score" in item
                        for item in candidates
                    )
                )

            else:

                candidates = candidates[:top_k]

            for rank, item in enumerate(
                candidates,
                start=1,
            ):

                item["rank"] = rank

            result["results"] = candidates

            result["count"] = len(candidates)

            result["status"] = (
                "success"
                if candidates
                else "no_results"
            )

            return result

        except Exception as error:

            db.rollback()

            result["error"] = (
                "Hybrid search failed: "
                + type(error).__name__
            )

            return result

        finally:

            result["total_latency_ms"] = round(
                (time.perf_counter() - started)
                * 1000,
                3,
            )


hybrid_service = HybridService()