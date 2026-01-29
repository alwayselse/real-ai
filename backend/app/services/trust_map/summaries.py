from .schemas import TrustRateWindow, TrustSummary


def _pct(rate: float) -> str:
    return f"{rate * 100:.2f}%"


def build_trust_summaries(
    rates_window: TrustRateWindow,
) -> TrustSummary:
    """
    Builds human-readable trust summaries.

    No interpretation.
    No decisions.
    """

    summaries: list[str] = []

    for r in rates_window.rates:
        sentence = (
            f"{r.model} shows a {_pct(r.rate)} {r.error_type} rate "
            f"in {r.domain} ({rates_window.window}, "
            f"{r.error_count}/{r.output_count})."
        )
        summaries.append(sentence)

    return TrustSummary(
        window=rates_window.window,
        summaries=summaries,
    )
