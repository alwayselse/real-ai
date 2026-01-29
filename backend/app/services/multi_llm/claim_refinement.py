"""
Probe 1: Claim Refinement

Uses Llama-3-8b to refine claim boundaries and detect ambiguity.

This probe does NOT judge truth. It only detects:
- Ambiguous claim boundaries (compound claims)
- Vague or unclear phrasing
- Claims that need refinement
"""

import json
import re
from typing import List

from .cf_client import cf_client
from .schemas import ProbeReport, ProbeSignal, ClaimRefinementSignal


CLAIM_REFINEMENT_MODEL = "@cf/meta/llama-3-8b-instruct"

CLAIM_REFINEMENT_PROMPT = """You are analyzing an AI-generated answer for claim boundary clarity.

Your job is to identify claims that are ambiguous, compound, or unclear.

DO NOT judge if claims are true or false.
DO NOT provide confidence scores about correctness.
ONLY identify structural issues with claims.

Answer to analyze:
{answer_text}

For each problematic claim, output EXACTLY this format:
CLAIM: [the claim text]
REASON: [why it's ambiguous/compound/unclear]
AMBIGUITY: [0.0-1.0 score, where 1.0 = very ambiguous]

Example output:
CLAIM: The system works well and is very efficient.
REASON: Compound claim mixing functionality and performance
AMBIGUITY: 0.7

CLAIM: It might be possible to do this.
REASON: Vague hedging language without specific commitment
AMBIGUITY: 0.6

Now analyze the answer above. Output ONLY claims with issues."""


def parse_claim_refinement_response(raw_response: str) -> List[ClaimRefinementSignal]:
    """
    Parse the probe's response into structured signals.
    """
    signals = []
    
    # Split by CLAIM: markers
    claim_blocks = re.split(r'\n(?=CLAIM:)', raw_response.strip())
    
    for block in claim_blocks:
        if not block.strip():
            continue
        
        # Extract claim text
        claim_match = re.search(r'CLAIM:\s*(.+)', block)
        if not claim_match:
            continue
        claim_text = claim_match.group(1).strip()
        
        # Extract reason
        reason_match = re.search(r'REASON:\s*(.+)', block)
        reason = reason_match.group(1).strip() if reason_match else "Ambiguous claim structure"
        
        # Extract ambiguity score
        ambiguity_match = re.search(r'AMBIGUITY:\s*([\d.]+)', block)
        ambiguity = float(ambiguity_match.group(1)) if ambiguity_match else 0.5
        ambiguity = max(0.0, min(1.0, ambiguity))  # Clamp to 0-1
        
        signals.append(
            ClaimRefinementSignal(
                signal_type="ambiguous_claim",
                claim_text=claim_text,
                reason=reason,
                confidence=ambiguity,  # Probe's confidence in detecting ambiguity
                ambiguity_score=ambiguity
            )
        )
    
    return signals


async def run_claim_refinement_probe(
    answer_text: str,
    request_id: str
) -> ProbeReport:
    """
    Run Probe 1: Claim Refinement.
    
    Detects ambiguous claim boundaries and unclear phrasing.
    """
    
    prompt = CLAIM_REFINEMENT_PROMPT.format(answer_text=answer_text)
    
    result = await cf_client.generate(
        model=CLAIM_REFINEMENT_MODEL,
        prompt=prompt,
        max_tokens=800,
        temperature=0.2
    )
    
    if not result["success"]:
        return ProbeReport(
            probe_name="claim_refinement",
            model_used=CLAIM_REFINEMENT_MODEL,
            execution_time_ms=result["execution_time_ms"],
            prompt_sent=prompt,
            raw_response="",
            extracted_signals=[],
            signal_count=0,
            reasoning_summary="Probe execution failed",
            success=False,
            error_message=result["error"]
        )
    
    # Parse response into signals
    signals = parse_claim_refinement_response(result["response"])
    
    # Generate summary
    if signals:
        summary = f"Detected {len(signals)} ambiguous claims with avg ambiguity {sum(s.ambiguity_score for s in signals) / len(signals):.2f}"
    else:
        summary = "No ambiguous claims detected"
    
    return ProbeReport(
        probe_name="claim_refinement",
        model_used=CLAIM_REFINEMENT_MODEL,
        execution_time_ms=result["execution_time_ms"],
        prompt_sent=prompt,
        raw_response=result["response"],
        extracted_signals=signals,
        signal_count=len(signals),
        reasoning_summary=summary,
        success=True,
        error_message=None
    )
