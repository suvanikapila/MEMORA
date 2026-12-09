import torch
import torch.nn as nn


torch.manual_seed(42)


# ==========================================
# 1. VOCABULARY
# ==========================================

vocabulary = {
    "resume": 0,
    "cv": 1,
    "interview": 2,
    "invoice": 3,
    "payment": 4,
    "meeting": 5
}

vocab_size = len(vocabulary)

embedding_dim = 4


# ==========================================
# 2. CREATE EMBEDDING LAYER
# ==========================================

embedding_layer = nn.Embedding(
    num_embeddings=vocab_size,
    embedding_dim=embedding_dim
)

print("=== EMBEDDING MATRIX ===")

print(embedding_layer.weight)

print(
    "\nMatrix shape:",
    embedding_layer.weight.shape
)


# ==========================================
# 3. SINGLE WORD EMBEDDING
# ==========================================

token_id = torch.tensor(
    vocabulary["resume"]
)

word_embedding = embedding_layer(
    token_id
)

print("\n=== WORD EMBEDDING ===")

print("Word: resume")

print("Token ID:", token_id.item())

print("Embedding:", word_embedding)

print("Shape:", word_embedding.shape)


# ==========================================
# 4. MULTIPLE TOKEN EMBEDDINGS
# ==========================================

sentence = [
    "resume",
    "interview",
    "meeting"
]

token_ids = torch.tensor([
    vocabulary[word]
    for word in sentence
])

token_embeddings = embedding_layer(
    token_ids
)

print("\n=== TOKEN EMBEDDINGS ===")

print("Tokens:", sentence)

print("Token IDs:", token_ids)

print("Embeddings:", token_embeddings)

print("Shape:", token_embeddings.shape)


# ==========================================
# 5. MEAN POOLING
# ==========================================

sentence_embedding = (
    token_embeddings.mean(dim=0)
)

print("\n=== SENTENCE EMBEDDING ===")

print(sentence_embedding)

print(
    "Shape:",
    sentence_embedding.shape
)


# ==========================================
# 6. TRAINABLE PARAMETERS
# ==========================================

parameters = sum(
    parameter.numel()
    for parameter in embedding_layer.parameters()
    if parameter.requires_grad
)

print("\n=== MODEL PARAMETERS ===")

print("Vocabulary size:", vocab_size)

print("Embedding dimension:", embedding_dim)

print("Trainable parameters:", parameters)


# ==========================================
# 7. VERIFY EMBEDDING LOOKUP
# ==========================================

assert torch.allclose(
    word_embedding,
    embedding_layer.weight[
        vocabulary["resume"]
    ]
)

print("\nEmbedding lookup verified.")


# ==========================================
# 8. ONE-HOT EQUIVALENCE
# ==========================================

one_hot = torch.nn.functional.one_hot(
    token_id,
    num_classes=vocab_size
).float()

manual_embedding = (
    one_hot @ embedding_layer.weight
)

assert torch.allclose(
    manual_embedding,
    word_embedding
)

print("\nOne-hot vector:", one_hot)

print(
    "Matrix multiplication result:",
    manual_embedding
)

print("One-hot equivalence verified.")


print("\nEMBEDDING FUNDAMENTALS COMPLETED")