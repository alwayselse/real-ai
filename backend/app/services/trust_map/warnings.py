from typing import List, Dict, Any


def generate_trust_warnings(
    trust_context: Dict[str, Any]
) -> List[str]:
    """
    Generates non-blocking, user-visible warnings
    based on historical trust observations.

    No decisions. No blocking. No routing.
    """

    warnings: List[str] = []

    observations = trust_context["observations"]
    stability = trust_context["stability"]

    # Rule 1 — Elevated error rate
    if (
        observations["total_events"] >= 10
        and observations["error_rate"] >= 0.20
    ):
        warnings.append(
            "This model has shown a higher-than-average error rate in this domain."
        )

    # Rule 2 — Common failure modes
    if observations["common_failure_modes"]:
        modes = ", ".join(observations["common_failure_modes"])
        warnings.append(
            f"Common historical failure modes for this model include: {modes}."
        )

    # Rule 3 — Low data stability
    if stability == "low":
        warnings.append(
            "Trust data is based on limited observations and may be incomplete."
        )

    return warnings
