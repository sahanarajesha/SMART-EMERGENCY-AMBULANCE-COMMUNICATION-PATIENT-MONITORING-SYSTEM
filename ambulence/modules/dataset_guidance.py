import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATASET = (
    Path(__file__).resolve().parent.parent
    / "datasets"
    / "merged_data.csv"
)

def get_condition_guidance(condition):

    df = pd.read_csv(DATASET)

    df = df[["question", "answer"]].dropna()

    # Search using both questions and answers
    documents = (
        df["question"].astype(str) + " " +
        df["answer"].astype(str)
    )

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    vectors = vectorizer.fit_transform(documents)

    condition_vector = vectorizer.transform([condition])

    scores = cosine_similarity(
        condition_vector, vectors
    )[0]

    best_index = scores.argmax()

    if scores[best_index] < 0.05:
        return None

    return {
        "question": df.iloc[best_index]["question"],
        "guidance": df.iloc[best_index]["answer"],
        "score": round(float(scores[best_index]), 3)
    }