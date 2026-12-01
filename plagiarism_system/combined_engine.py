# combined_engine.py

from .inference import predict_text_origin
from .plagiarism_model import calculate_plagiarism_score
from .text_extractor import extract_text_from_txt
from stylometry import extract_stylometric_features


def stylometry_adjustment(text: str, predicted_label: str, confidence: float):
    """
    Adjust ML confidence using stylometric signals.
    """

    features = extract_stylometric_features(text)

    if not features:
        return confidence  # no change

    avg_sentence = features["avg_sentence_length"]
    lexical_div = features["lexical_diversity"]

    adjusted_conf = confidence

    # 🔹 AI tends to have:
    # - medium sentence length (15–22)
    # - higher lexical diversity
    if 15 <= avg_sentence <= 22:
        adjusted_conf += 3

    if lexical_div > 0.6:
        adjusted_conf += 2

    # 🔹 Human tends to:
    # - more uneven sentence length
    # - slightly lower lexical diversity
    if avg_sentence < 12 or avg_sentence > 25:
        adjusted_conf -= 2

    if lexical_div < 0.45:
        adjusted_conf -= 2

    # Clamp between 0–100
    adjusted_conf = max(0, min(100, adjusted_conf))

    return round(adjusted_conf, 2)


def analyze_text(input_source: str, is_file: bool = False):
    """
    input_source: raw text OR file path
    is_file: True if input_source is a file path
    """

    # ----------------------------
    # Step 1: Extract text
    # ----------------------------
    if is_file:
        text = extract_text_from_txt(input_source)
    else:
        text = input_source

    if not text or len(text.strip()) < 50:
        return {
            "status": "error",
            "message": "Input text is too short or invalid"
        }

    # ----------------------------
    # Step 2: ML Prediction
    # ----------------------------
    origin_result = predict_text_origin(text)

    predicted_label = origin_result["predicted_label"]
    confidence = origin_result["confidence"]

    # ----------------------------
    # Step 3: Stylometry Boost
    # ----------------------------
    boosted_confidence = stylometry_adjustment(
        text,
        predicted_label,
        confidence
    )

    # ----------------------------
    # Step 4: Plagiarism
    # ----------------------------
    plagiarism_score = calculate_plagiarism_score(text)

    if plagiarism_score < 20:
        risk = "Low"
    elif plagiarism_score < 50:
        risk = "Medium"
    else:
        risk = "High"

    # ----------------------------
    # Step 5: Final Output
    # ----------------------------
    return {
        "status": "success",
        "text_origin": predicted_label,
        "origin_confidence": boosted_confidence,
        "plagiarism_percentage": plagiarism_score,
        "risk_level": risk,
        "distribution": origin_result["distribution"]
    }


# CLI testing
if __name__ == "__main__":
    result = analyze_text(
        "/Users/nami.nanavati2812/Documents/project/test_data/test_001.txt",
        is_file=True
    )

    print(result)
