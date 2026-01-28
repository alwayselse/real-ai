from .schemas import (
    MemoryContradictionReport,
    OverclaimReport,
    HallucinationReport,
)


def build_hallucination_report(
    contradictions: MemoryContradictionReport,
    overclaims: OverclaimReport,
) -> HallucinationReport:
    """
    Aggregates hallucination-related signals into a single report.

    This function makes no judgment.
    """

    return HallucinationReport(
        contradictions=contradictions,
        overclaims=overclaims,
    )
