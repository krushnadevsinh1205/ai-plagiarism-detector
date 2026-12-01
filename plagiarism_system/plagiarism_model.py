# plagiarism_model.py
import os
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(__file__)
REFERENCE_PATH = os.path.join(BASE_DIR, "../data/human")


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\[\d+\]", " ", text)
    text = re.sub(r"\d+", " ", text)
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def load_reference_texts():
    texts = []
    for file in os.listdir(REFERENCE_PATH):
        if file.endswith(".txt"):
            with open(os.path.join(REFERENCE_PATH, file), "r", encoding="utf-8") as f:
                texts.append(clean_text(f.read()))
    return texts


REFERENCE_TEXTS = load_reference_texts()


def calculate_plagiarism_score(input_text: str) -> float:
    cleaned_input = clean_text(input_text)

    if not cleaned_input or len(cleaned_input.split()) < 50:
        return 0.0

    corpus = REFERENCE_TEXTS + [cleaned_input]

    vectorizer = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2),
        stop_words="english"
    )

    tfidf_matrix = vectorizer.fit_transform(corpus)

    input_vector = tfidf_matrix[-1]
    reference_vectors = tfidf_matrix[:-1]

    similarities = cosine_similarity(input_vector, reference_vectors)[0]
    max_similarity = np.max(similarities)

    return round(float(max_similarity * 100), 2)
