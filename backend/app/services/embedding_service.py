
import os
import time
import logging

from pathlib import Path

import numpy as np

from dotenv import load_dotenv

from google import genai
from google.genai import types


ROOT = Path(__file__).resolve().parents[3]

load_dotenv(ROOT / ".env")

logger = logging.getLogger("memora.embedding")


class EmbeddingService:

    VERSION = "1.0.0"

    MAX_BATCH_SIZE = 20

    MAX_INPUT_CHARACTERS = 4000

    MAX_ATTEMPTS = 3

    SUPPORTED_TASKS = {
        "RETRIEVAL_DOCUMENT",
        "RETRIEVAL_QUERY"
    }

    RETRYABLE_CODES = {
        429, 500, 502, 503, 504
    }


    # ======================================
    # 1. INITIALIZATION
    # ======================================

    def __init__(self):

        self.api_key = os.getenv(
            "GEMINI_API_KEY"
        )

        self.model = os.getenv(
            "GEMINI_EMBEDDING_MODEL",
            "gemini-embedding-001"
        )

        self.dimension = int(
            os.getenv(
                "EMBEDDING_DIMENSION",
                "768"
            )
        )

        if not 128 <= self.dimension <= 3072:

            raise ValueError(
                "Invalid embedding dimension."
            )

        self.client = None


    def initialize(self):

        if self.client is not None:

            return True

        if not self.api_key:

            return False

        self.client = genai.Client(

            api_key=self.api_key,

            http_options=types.HttpOptions(
                timeout=30000
            )
        )

        return True


    # ======================================
    # 2. EMBEDDING VALIDATION
    # ======================================

    def validate_embedding(self, values):

        vector = np.asarray(
            values,
            dtype=np.float32
        )

        if vector.shape != (self.dimension,):

            raise ValueError(
                "Unexpected embedding dimension."
            )

        if not np.isfinite(vector).all():

            raise ValueError(
                "Embedding contains invalid values."
            )

        norm = float(
            np.linalg.norm(vector)
        )

        if not np.isfinite(norm) or norm <= 1e-12:

            raise ValueError(
                "Invalid embedding norm."
            )

        normalized = vector / norm

        if not np.isclose(
            np.linalg.norm(normalized),
            1.0,
            atol=1e-5
        ):

            raise ValueError(
                "Normalization failed."
            )

        return normalized.tolist()


    # ======================================
    # 3. ERROR CLASSIFICATION
    # ======================================

    @staticmethod
    def get_error_code(error):

        for attribute in ("code", "status_code"):

            value = getattr(
                error,
                attribute,
                None
            )

            try:

                return int(value)

            except (TypeError, ValueError):

                continue

        return None


    # ======================================
    # 4. CORE EMBEDDING METHOD
    # ======================================

    def embed(
        self,
        texts,
        task_type,
        allow_external_processing=False
    ):

        start = time.perf_counter()

        result = {

            "status": "failed",

            "provider": "google",

            "model": self.model,

            "embedding_version": self.VERSION,

            "dimension": self.dimension,

            "task_type": task_type,

            "normalized": False,

            "embeddings": [],

            "count": 0,

            "attempts": 0,

            "latency_ms": None,

            "error": None,

            "error_code": None
        }

        try:

            # Privacy authorization

            if not allow_external_processing:

                result["error"] = (
                    "External processing not authorized."
                )

                return result


            # Validate task type

            if task_type not in self.SUPPORTED_TASKS:

                result["error"] = (
                    "Unsupported embedding task."
                )

                return result


            # Validate model configuration

            if self.model != "gemini-embedding-001":

                result["error"] = (
                    "Unsupported embedding model "
                    "for this service configuration."
                )

                return result


            # Validate batch

            if isinstance(texts, str):

                texts = [texts]

            if not isinstance(texts, list):

                result["error"] = (
                    "Input must be a string or list."
                )

                return result

            if not 1 <= len(texts) <= self.MAX_BATCH_SIZE:

                result["error"] = (
                    "Invalid embedding batch size."
                )

                return result


            cleaned_texts = []

            for text in texts:

                if not isinstance(text, str):

                    result["error"] = (
                        "Every input must be a string."
                    )

                    return result

                text = text.strip()

                if not text:

                    result["error"] = (
                        "Empty text cannot be embedded."
                    )

                    return result

                if len(text) > self.MAX_INPUT_CHARACTERS:

                    result["error"] = (
                        "Input exceeds character limit. "
                        "Chunk the document first."
                    )

                    return result

                cleaned_texts.append(text)


            # Initialize API client

            if not self.initialize():

                result["error"] = (
                    "Embedding API key not configured."
                )

                return result


            # ==================================
            # 5. API CALL WITH RETRIES
            # ==================================

            for attempt in range(
                1,
                self.MAX_ATTEMPTS + 1
            ):

                result["attempts"] = attempt

                try:

                    response = (
                        self.client.models.embed_content(

                            model=self.model,

                            contents=cleaned_texts,

                            config=types.EmbedContentConfig(

                                task_type=task_type,

                                output_dimensionality=(
                                    self.dimension
                                )
                            )
                        )
                    )

                    embeddings = response.embeddings

                    if not embeddings:

                        raise ValueError(
                            "No embeddings returned."
                        )

                    if len(embeddings) != len(cleaned_texts):

                        raise ValueError(
                            "Embedding count mismatch."
                        )


                    # Validate and normalize vectors

                    vectors = []

                    for embedding in embeddings:

                        vector = self.validate_embedding(
                            embedding.values
                        )

                        vectors.append(vector)


                    result.update({

                        "status": "embedded",

                        "embeddings": vectors,

                        "count": len(vectors),

                        "normalized": True,

                        "error": None,

                        "error_code": None
                    })

                    return result


                except Exception as error:

                    code = self.get_error_code(error)

                    result["error_code"] = code

                    result["error"] = (
                        f"Embedding generation failed: "
                        f"{type(error).__name__}"
                    )

                    logger.warning(

                        "Embedding attempt failed. "
                        "Attempt=%s Code=%s Type=%s",

                        attempt,

                        code,

                        type(error).__name__
                    )

                    should_retry = (

                        code in self.RETRYABLE_CODES

                        and attempt < self.MAX_ATTEMPTS
                    )

                    if not should_retry:

                        return result

                    delay = 2 ** (attempt - 1)

                    time.sleep(delay)


            return result


        except Exception as error:

            result["error"] = (
                f"Embedding service failure: "
                f"{type(error).__name__}"
            )

            return result


        finally:

            result["latency_ms"] = round(

                (time.perf_counter() - start) * 1000,

                3
            )


    # ======================================
    # 6. DOCUMENT EMBEDDING INTERFACE
    # ======================================

    def embed_documents(
        self,
        documents,
        allow_external_processing=False
    ):

        return self.embed(

            texts=documents,

            task_type="RETRIEVAL_DOCUMENT",

            allow_external_processing=(
                allow_external_processing
            )
        )


    # ======================================
    # 7. QUERY EMBEDDING INTERFACE
    # ======================================

    def embed_query(
        self,
        query,
        allow_external_processing=False
    ):

        return self.embed(

            texts=[query],

            task_type="RETRIEVAL_QUERY",

            allow_external_processing=(
                allow_external_processing
            )
        )


    # ======================================
    # 8. SERVICE STATUS
    # ======================================

    def get_status(self):

        return {

            "configured": bool(self.api_key),

            "client_initialized": (
                self.client is not None
            ),

            "provider": "google",

            "model": self.model,

            "dimension": self.dimension,

            "version": self.VERSION
        }


    # ======================================
    # 9. RESOURCE CLEANUP
    # ======================================

    def close(self):

        if self.client is not None:

            try:

                self.client.close()

            finally:

                self.client = None


embedding_service = EmbeddingService()
