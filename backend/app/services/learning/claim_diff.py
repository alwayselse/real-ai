import re
from .schemas import ClaimDiff


def diff_claim_with_correction(
    claim_text: str,
    user_comment: str,
) -> ClaimDiff:
    """
    Diffs a claim against a user correction comment.

    This does NOT validate correctness.
    It only extracts what the user rejected.
    """

    quoted_match = re.search(r"['\"]([^'\"]+)['\"]", user_comment)

    if quoted_match:
        rejected = quoted_match.group(1)
        remaining = claim_text.replace(rejected, "").strip()

        return ClaimDiff(
            original_claim=claim_text,
            rejected_text=rejected,
            remaining_text=remaining if remaining else None,
            diff_type="explicit_span_rejection",
        )

    return ClaimDiff(
        original_claim=claim_text,
        rejected_text=None,
        remaining_text=None,
        diff_type="unspecified_rejection",
    )
