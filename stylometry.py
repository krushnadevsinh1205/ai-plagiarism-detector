# stylometry.py

import re
import numpy as np


def extract_stylometric_features(text: str):
    """
    Extract basic stylometric features from text.
    Returns a dictionary of features.
    """

    if not text or len(text.strip()) == 0:
        return None

    # ----------------------------
    # Basic Cleaning
    # ----------------------------
    words = re.findall(r"\b\w+\b", text)
    sentences = re.split(r"[.!?]+", text)

    words = [w for w in words if w.strip()]
    sentences = [s for s in sentences if s.strip()]

    if len(words) == 0:
        return None

    # ----------------------------
    # Feature Calculations
    # ----------------------------
    avg_word_length = np.mean([len(w) for w in words])

    avg_sentence_length = (
        len(words) / len(sentences)
        if len(sentences) > 0
        else 0
    )

    lexical_diversity = len(set(words)) / len(words)

    punctuation_count = len(re.findall(r"[,:;!?]", text))
    punctuation_density = punctuation_count / len(text)

    uppercase_ratio = sum(1 for c in text if c.isupper()) / len(text)

    # ----------------------------
    # Return Feature Dictionary
    # ----------------------------
    return {
        "avg_word_length": round(avg_word_length, 3),
        "avg_sentence_length": round(avg_sentence_length, 3),
        "lexical_diversity": round(lexical_diversity, 3),
        "punctuation_density": round(punctuation_density, 5),
        "uppercase_ratio": round(uppercase_ratio, 5),
    }
