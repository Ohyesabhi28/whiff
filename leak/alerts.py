"""When to raise the alarm. A demo rule, not a safety standard."""

MIN_CONFIDENCE = 0.5


def status(confidence: float, level: float, threshold: float) -> str:
    if confidence < MIN_CONFIDENCE:
        return "unsure"
    return "alert" if level >= threshold else "clear"
