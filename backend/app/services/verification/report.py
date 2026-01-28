from .schemas import (
    OverconfidenceReport,
    MemoryGroundingReport,
    ConfidenceScoreReport,
    VerificationReport,
)


def build_verification_report(
    overconfidence: OverconfidenceReport,
    memory_grounding: MemoryGroundingReport,
    confidence: ConfidenceScoreReport,
) -> VerificationReport:
    """
    Aggregates verification signals into a single report.

    This function performs no analysis.
    It only packages results.
    """

    return VerificationReport(
        overconfidence=overconfidence,
        memory_grounding=memory_grounding,
        confidence=confidence,
    )
