from .schemas import (
    OverconfidenceReport,
    MemoryGroundingReport,
    ConfidenceScoreReport,
)


def compute_confidence_score(
    overconfidence: OverconfidenceReport,
    memory_grounding: MemoryGroundingReport,
) -> ConfidenceScoreReport:
    """
    Computes a justification confidence score (0–1).

    This does NOT measure truth.
    It measures visible support and risk signals.
    """

    score = 0.5
    components = {
        "base": 0.5,
        "memory_grounding": 0.0,
        "overconfidence_penalty": 0.0,
    }

    if memory_grounding.grounded:
        score += 0.3
        components["memory_grounding"] = +0.3
    else:
        score -= 0.2
        components["memory_grounding"] = -0.2

    if overconfidence.detected:
        score -= 0.2
        components["overconfidence_penalty"] = -0.2

    score = max(0.0, min(1.0, score))

    return ConfidenceScoreReport(
        score=round(score, 2),
        components=components,
    )
