"""
Probe 2: Assumption Detection

Uses Mistral-7b to detect unstated assumptions and logical gaps.

This probe does NOT judge truth. It only identifies:
- Implicit assumptions
- Unstated prerequisites
- Logical leaps
"""

import json
import re
from typing import List

from .cf_client import cf_client
from .schemas import ProbeReport, AssumptionSignal


ASSUMPTION_DETECTION_MODEL = "@cf/mistralai/mistral-small-3.1-24b-instruct"

ASSUMPTION_DETECTION_PROMPT = """You are analyzing an AI-generated answer for unstated assumptions.

Your job is to identify implicit assumptions and logical prerequisites.

DO NOT judge if the answer is correct.
DO NOT evaluate truth or factuality.
ONLY identify what the answer assumes without stating.

Answer to analyze:
{answer_text}

For each unstated assumption, output EXACTLY this format:
CLAIM: [the claim that makes an assumption]
ASSUMPTION: [what is being assumed without stating]
REASON: [why this is an assumption]

Example output:
CLAIM: This approach will work in production.
ASSUMPTION: The production environment matches the development setup
REASON: Assumes environment parity without verification

CLAIM: Users will understand the interface.
ASSUMPTION: Users have prior experience with similar interfaces
REASON: Assumes familiarity without onboarding

Now analyze the answer above. Output ONLY identifiable assumptions."""


def parse_assumption_response(raw_response: str) -> List[AssumptionSignal]:
    """
    Parse the probe's response into structured signals.
    """
    signals = []
    
    # Split by CLAIM: markers
    assumption_blocks = re.split(r'\n(?=CLAIM:)', raw_response.strip())
    
    for block in assumption_blocks:
        if not block.strip():
            continue
        
        # Extract claim text
        claim_match = re.search(r'CLAIM:\s*(.+)', block)
        if not claim_match:
            continue
        claim_text = claim_match.group(1).strip()
        
        # Extract assumption
        assumption_match = re.search(r'ASSUMPTION:\s*(.+)', block)
        assumption_text = assumption_match.group(1).strip() if assumption_match else "Unstated assumption detected"
        
        # Extract reason
        reason_match = re.search(r'REASON:\s*(.+)', block)
        reason = reason_match.group(1).strip() if reason_match else "Logical gap identified"
        
        signals.append(
            AssumptionSignal(
                signal_type="unstated_assumption",
                claim_text=claim_text,
                reason=reason,
                confidence=0.7,  # Fixed confidence for assumptions
                assumption_text=assumption_text
            )
        )
    
    return signals


async def run_assumption_detection_probe(
    answer_text: str,
    request_id: str
) -> ProbeReport:
    """
    Run Probe 2: Assumption Detection.
    
    Identifies unstated assumptions and logical prerequisites.
    """
    
    prompt = ASSUMPTION_DETECTION_PROMPT.format(answer_text=answer_text)
    
    result = await cf_client.generate(
        model=ASSUMPTION_DETECTION_MODEL,
        prompt=prompt,
        max_tokens=800,
        temperature=0.2
    )
    
    if not result["success"]:
        return ProbeReport(
            probe_name="assumption_detection",
            model_used=ASSUMPTION_DETECTION_MODEL,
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
    signals = parse_assumption_response(result["response"])
    
    # Generate summary
    if signals:
        summary = f"Detected {len(signals)} unstated assumptions"
    else:
        summary = "No unstated assumptions detected"
    
    return ProbeReport(
        probe_name="assumption_detection",
        model_used=ASSUMPTION_DETECTION_MODEL,
        execution_time_ms=result["execution_time_ms"],
        prompt_sent=prompt,
        raw_response=result["response"],
        extracted_signals=signals,
        signal_count=len(signals),
        reasoning_summary=summary,
        success=True,
        error_message=None
    )
