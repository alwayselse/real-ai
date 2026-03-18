"""
Probe 3: Counterexample Generation

Uses Qwen-1.5-7b to generate plausible counterexamples and edge cases.

This probe does NOT judge truth. It only generates:
- Plausible alternative scenarios
- Edge cases
- Situations where claims might not hold
"""

import json
import re
from typing import List

from .cf_client import cf_client
from .schemas import ProbeReport, CounterexampleSignal


COUNTEREXAMPLE_GENERATION_MODEL = "@cf/meta/llama-4-scout-17b-16e-instruct"

COUNTEREXAMPLE_GENERATION_PROMPT = """You are analyzing an AI-generated answer for potential counterexamples.

Your job is to generate plausible scenarios where claims might not hold.

DO NOT judge if claims are true or false.
DO NOT evaluate correctness.
ONLY generate reasonable alternative scenarios.

Answer to analyze:
{answer_text}

For each claim with potential counterexamples, output EXACTLY this format:
CLAIM: [the claim to test]
COUNTEREXAMPLE: [a plausible scenario where this might not hold]
REASON: [why this counterexample is relevant]

Example output:
CLAIM: This algorithm always finds the optimal solution.
COUNTEREXAMPLE: In graphs with negative cycles, the algorithm may not converge
REASON: Edge case where standard assumptions break down

CLAIM: Users prefer faster interfaces.
COUNTEREXAMPLE: Users may prefer slower, more informative interfaces for critical tasks
REASON: Context-dependent preference contradicting general claim

Now analyze the answer above. Output ONLY relevant counterexamples."""


def parse_counterexample_response(raw_response: str) -> List[CounterexampleSignal]:
    """
    Parse the probe's response into structured signals.
    """
    signals = []
    
    # Split by CLAIM: markers
    counterexample_blocks = re.split(r'\n(?=CLAIM:)', raw_response.strip())
    
    for block in counterexample_blocks:
        if not block.strip():
            continue
        
        # Extract claim text
        claim_match = re.search(r'CLAIM:\s*(.+)', block)
        if not claim_match:
            continue
        claim_text = claim_match.group(1).strip()
        
        # Extract counterexample
        counterexample_match = re.search(r'COUNTEREXAMPLE:\s*(.+)', block)
        counterexample_text = counterexample_match.group(1).strip() if counterexample_match else "Alternative scenario exists"
        
        # Extract reason
        reason_match = re.search(r'REASON:\s*(.+)', block)
        reason = reason_match.group(1).strip() if reason_match else "Edge case identified"
        
        signals.append(
            CounterexampleSignal(
                signal_type="counterexample",
                claim_text=claim_text,
                reason=reason,
                confidence=0.6,  # Fixed confidence for counterexamples
                counterexample_text=counterexample_text
            )
        )
    
    return signals


async def run_counterexample_generation_probe(
    answer_text: str,
    request_id: str
) -> ProbeReport:
    """
    Run Probe 3: Counterexample Generation.
    
    Generates plausible counterexamples and edge cases.
    """
    
    prompt = COUNTEREXAMPLE_GENERATION_PROMPT.format(answer_text=answer_text)
    
    result = await cf_client.generate(
        model=COUNTEREXAMPLE_GENERATION_MODEL,
        prompt=prompt,
        max_tokens=800,
        temperature=0.3  # Slightly higher for creative counterexamples
    )
    
    if not result["success"]:
        return ProbeReport(
            probe_name="counterexample_generation",
            model_used=COUNTEREXAMPLE_GENERATION_MODEL,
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
    signals = parse_counterexample_response(result["response"])
    
    # Generate summary
    if signals:
        summary = f"Generated {len(signals)} plausible counterexamples"
    else:
        summary = "No counterexamples generated"
    
    return ProbeReport(
        probe_name="counterexample_generation",
        model_used=COUNTEREXAMPLE_GENERATION_MODEL,
        execution_time_ms=result["execution_time_ms"],
        prompt_sent=prompt,
        raw_response=result["response"],
        extracted_signals=signals,
        signal_count=len(signals),
        reasoning_summary=summary,
        success=True,
        error_message=None
    )
