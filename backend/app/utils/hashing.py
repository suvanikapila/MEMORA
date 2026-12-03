
import hashlib
import json


def generate_content_hash(data: dict) -> str:

    hash_data = {
        "title": data["title"],
        "content": data["content"],
        "source": data["source"]
    }

    serialized_data = json.dumps(
        hash_data,
        sort_keys=True
    )

    encoded_data = serialized_data.encode("utf-8")

    return hashlib.sha256(encoded_data).hexdigest()
