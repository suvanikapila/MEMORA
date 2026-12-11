import logging

from threading import Lock
from sentence_transformers import CrossEncoder


logger = logging.getLogger("memora.reranking")


class RerankingService:

    MODEL_NAME = (
        "cross-encoder/ms-marco-MiniLM-L6-v2"
    )

    def __init__(self):

        self.model = None

        self.lock = Lock()

    def initialize(self):

        if self.model is None:

            self.model = CrossEncoder(
                self.MODEL_NAME,
                device="cpu",
                max_length=512,
            )

    def rerank(
        self,
        query,
        candidates,
        top_k=5,
    ):

        if not candidates:
            return []

        try:

            with self.lock:

                self.initialize()

                pairs = [
                    (
                        query,
                        item["content"],
                    )
                    for item in candidates
                ]

                scores = self.model.predict(
                    pairs,
                    batch_size=8,
                    show_progress_bar=False,
                )

            results = []

            for item, score in zip(
                candidates,
                scores,
            ):

                enriched = dict(item)

                enriched["rerank_score"] = float(
                    score
                )

                results.append(enriched)

            results.sort(
                key=lambda item: item["rerank_score"],
                reverse=True,
            )

            return results[:top_k]

        except Exception as error:

            logger.warning(
                "Reranking unavailable. Type=%s",
                type(error).__name__,
            )

            return candidates[:top_k]


reranking_service = RerankingService()