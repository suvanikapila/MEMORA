import numpy as np

from gensim.models import Word2Vec, FastText


# ==========================================
# 1. SYNTHETIC TRAINING CORPUS
# ==========================================

sentences = [

    "submit your resume for the job",
    "submit your cv for the job",
    "upload your resume for recruitment",
    "upload your cv for recruitment",
    "update your resume before the interview",
    "update your cv before the interview",
    "the company scheduled an interview",
    "the recruiter scheduled an interview",
    "apply for the internship opportunity",
    "apply for the job opportunity",

    "pay the electricity bill today",
    "pay the pending invoice today",
    "the invoice requires payment",
    "the bill requires payment",
    "complete the bank transaction",
    "complete the online payment",
    "submit the expense reimbursement",

    "attend the project meeting tomorrow",
    "attend the team discussion tomorrow",
    "schedule a meeting with the manager",
    "schedule a discussion with the manager",

    "prepare for the semester examination",
    "prepare for the university exam",
    "submit the academic assignment",
    "complete the university coursework",

    "playing football is enjoyable",
    "the player enjoys playing football",
    "players play football every day"
]


corpus = [
    sentence.lower().split()
    for sentence in sentences
]


print("Training sentences:", len(corpus))


# ==========================================
# 2. TRAIN CBOW
# ==========================================

cbow = Word2Vec(
    sentences=corpus,
    vector_size=50,
    window=3,
    min_count=1,
    sg=0,
    negative=5,
    workers=1,
    epochs=200,
    seed=42
)


# ==========================================
# 3. TRAIN SKIP-GRAM
# ==========================================

skipgram = Word2Vec(
    sentences=corpus,
    vector_size=50,
    window=3,
    min_count=1,
    sg=1,
    negative=5,
    workers=1,
    epochs=200,
    seed=42
)


# ==========================================
# 4. TRAIN FASTTEXT
# ==========================================

fasttext = FastText(
    sentences=corpus,
    vector_size=50,
    window=3,
    min_count=1,
    sg=1,
    negative=5,
    min_n=3,
    max_n=6,
    bucket=10000,
    workers=1,
    epochs=200,
    seed=42
)


# ==========================================
# 5. COMPARE WORD SIMILARITIES
# ==========================================

word_pairs = [

    ("resume", "cv"),
    ("resume", "interview"),
    ("invoice", "bill"),
    ("invoice", "payment"),
    ("meeting", "discussion"),
    ("exam", "examination"),
    ("resume", "electricity")
]


models = {
    "CBOW": cbow,
    "Skip-gram": skipgram,
    "FastText": fasttext
}


for name, model in models.items():

    print("\n" + "=" * 45)

    print("MODEL:", name)

    print(
        "Vocabulary size:",
        len(model.wv.key_to_index)
    )

    print(
        "Embedding dimension:",
        model.wv.vector_size
    )

    print("\nWord similarities:")

    for word1, word2 in word_pairs:

        similarity = model.wv.similarity(
            word1,
            word2
        )

        print(
            f"{word1:12} "
            f"{word2:12} "
            f"{similarity:.4f}"
        )

    print("\nMost similar to resume:")

    for word, score in model.wv.most_similar(
        "resume",
        topn=5
    ):

        print(
            f"{word:15} {score:.4f}"
        )


# ==========================================
# 6. OUT-OF-VOCABULARY EXPERIMENT
# ==========================================

unknown_word = "playfulness"

print("\n=== UNKNOWN WORD EXPERIMENT ===")

print("Word:", unknown_word)

for name, model in models.items():

    in_vocabulary = (
        unknown_word
        in model.wv.key_to_index
    )

    print("\nModel:", name)

    print(
        "Present in training vocabulary:",
        in_vocabulary
    )

    try:

        vector = model.wv[unknown_word]

        print("Vector shape:", vector.shape)

        print(
            "Vector norm:",
            round(
                float(np.linalg.norm(vector)),
                4
            )
        )

        print("Vector generated successfully.")

    except KeyError:

        print("Cannot generate embedding.")


# ==========================================
# 7. VERIFY EMBEDDING DIMENSIONS
# ==========================================

for name, model in models.items():

    assert model.wv["resume"].shape == (50,)

    assert np.isfinite(
        model.wv["resume"]
    ).all()


assert (
    unknown_word
    not in fasttext.wv.key_to_index
)

assert fasttext.wv[
    unknown_word
].shape == (50,)


print("\nWORD EMBEDDING EXPERIMENT COMPLETED")