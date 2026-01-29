from typing import List, Dict, Any


def generate_trust_nudges(
    trust_context: Dict[str, Any]
) -> List[str]:
    """
    Generates soft, non-authoritative behavioral nudges
    based on historical trust observations.
    """

    nudges: List[str] = []

    observations = trust_context["observations"]
    stability = trust_context["stability"]

    # Nudge 1 — High error rate
    if (
        observations["total_events"] >= 10
        and observations["error_rate"] >= 0.20
    ):
        nudges.append(
            "Use extra care and clearly justify claims where possible."
        )

    # Nudge 2 — Overclaim / contradiction history
    if observations["common_failure_modes"]:
        nudges.append(
            "Avoid absolute or definitive language unless strongly supported."
        )

    # Nudge 3 — Low data stability
    if stability == "low":
        nudges.append(
            "If uncertain, explicitly acknowledge uncertainty."
        )

    return nudges
