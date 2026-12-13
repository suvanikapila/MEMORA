import json


class ContextService:

    MAX_CONTEXT_CHARACTERS = 12000

    MAX_CHUNKS_PER_NOTE = 3

    @staticmethod
    def normalize(text):

        return " ".join(
            text.lower().split()
        )

    def build_context(self, memories):

        sources = []

        seen_content = set()

        note_counts = {}

        for memory in memories:

            content = memory["content"].strip()

            normalized = self.normalize(content)

            if not normalized:
                continue

            if normalized in seen_content:
                continue

            note_id = memory["note_id"]

            count = note_counts.get(note_id, 0)

            if count >= self.MAX_CHUNKS_PER_NOTE:
                continue

            source = {

                "source_id": len(sources) + 1,

                "note_id": note_id,

                "chunk_id": memory["chunk_id"],

                "title": memory["title"],

                "content": content,

                "source": memory["source"],

                "similarity": memory["similarity"],
            }

            candidate_sources = sources + [source]

            candidate_context = json.dumps(
                candidate_sources,
                ensure_ascii=False,
            )

            if (
                len(candidate_context)
                > self.MAX_CONTEXT_CHARACTERS
            ):
                continue

            sources.append(source)

            seen_content.add(normalized)

            note_counts[note_id] = count + 1

        context = json.dumps(
            sources,
            ensure_ascii=False,
        ) if sources else ""

        return {

            "context": context,

            "sources": sources,

            "context_characters": len(context),

            "source_count": len(sources),
        }


context_service = ContextService()
