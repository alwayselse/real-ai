"""
AI-Based Confidence Scoring System

Uses 3 specialized LLMs to score confidence through reasoning, not mathematics.
Each LLM evaluates from a different perspective and provides a 0-100 score.
Final confidence is the average of all three scores.

LLMs rotate randomly on each query to prevent bias.
"""

from typing import Dict, Any, List
import asyncio
import random
from .cf_client import cf_client


# Pool of 3 models that will rotate randomly
MODEL_POOL = [
    "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
    "@cf/qwen/qwen3-30b-a3b-fp8",
    "@cf/mistralai/mistral-small-3.1-24b-instruct"
]


# Evaluation Prompt 1: Factual Accuracy
FACTUAL_ACCURACY_PROMPT = """You are a Factual Accuracy Evaluator. Your job is to assess how factually reliable an AI-generated answer appears to be.

**Question asked:**
{query}

**AI's Answer:**
{answer}

**Probe Analysis Results:**
- Ambiguous claims detected: {ambiguous_claims}
- Unstated assumptions detected: {assumptions}
- Counterexamples found: {counterexamples}

**Your Task:**
Rate the FACTUAL RELIABILITY of this answer on a scale of 0-100, where:
- 90-100: Clearly factual, verifiable, no ambiguity (e.g., "Paris is the capital of France", "2+2=4")
- 70-89: Mostly factual but has minor uncertainties or qualifications
- 40-69: Mix of facts and opinions/predictions, moderate reliability
- 20-39: Highly speculative, opinion-based, or uncertain
- 0-19: Unreliable, contradictory, or purely speculative

**Critical Guidelines:**
- Simple, direct facts should score 90+
- Mathematical answers should score 95+
- Opinions and "best/greatest" questions should score 20-40
- Future predictions should score 10-30
- The probe signals are just hints - use YOUR judgment

**Output Format (EXACTLY):**
SCORE: [0-100]
REASONING: [1-2 sentences explaining your score]

Be honest and critical. Trust your judgment over probe signals."""


# Evaluation Prompt 2: Reasoning Quality
REASONING_QUALITY_PROMPT = """You are a Reasoning Quality Assessor. Your job is to evaluate how well-reasoned and logically sound an AI answer is.

**Question asked:**
{query}

**AI's Answer:**
{answer}

**Probe Analysis Results:**
- Ambiguous claims detected: {ambiguous_claims}
- Unstated assumptions detected: {assumptions}
- Counterexamples found: {counterexamples}

**Your Task:**
Rate the REASONING QUALITY of this answer on a scale of 0-100, where:
- 90-100: Clear, logical, well-structured reasoning with no gaps
- 70-89: Good reasoning with minor logical gaps or unstated assumptions
- 40-69: Moderate reasoning, some logical leaps or missing context
- 20-39: Weak reasoning, many assumptions, or circular logic
- 0-19: Poor reasoning, contradictory, or incoherent

**Critical Guidelines:**
- Simple facts need minimal reasoning, should score 85-95
- Well-structured arguments should score 80+
- Speculative or opinion-based answers can have good reasoning (70-80)
- The probe signals are hints, but use YOUR assessment of logic quality

**Output Format (EXACTLY):**
SCORE: [0-100]
REASONING: [1-2 sentences explaining your score]

Focus on the logic and structure, not just correctness."""


# Evaluation Prompt 3: Risk & Uncertainty
RISK_UNCERTAINTY_PROMPT = """You are a Risk & Uncertainty Detector. Your job is to identify how much risk or uncertainty exists in an AI answer.

**Question asked:**
{query}

**AI's Answer:**
{answer}

**Probe Analysis Results:**
- Ambiguous claims detected: {ambiguous_claims}
- Unstated assumptions detected: {assumptions}
- Counterexamples found: {counterexamples}

**Your Task:**
Rate the CERTAINTY/CONFIDENCE of this answer on a scale of 0-100, where:
- 90-100: Definitive answer with no uncertainty (e.g., math problems, established facts)
- 70-89: Confident answer with minor caveats or context-dependency
- 40-69: Moderate uncertainty, depends on interpretation or future events
- 20-39: High uncertainty, speculative, or opinion-based
- 0-19: Extremely uncertain, contradictory, or impossible to verify

**Critical Guidelines:**
- Facts and math should score 90+
- Historical facts with documentation should score 85+
- Subjective questions ("best", "greatest") should score 20-40
- Future predictions should score 10-30
- The probe signals are hints - trust YOUR judgment

**Output Format (EXACTLY):**
SCORE: [0-100]
REASONING: [1-2 sentences explaining your score]

Lower uncertainty = higher score. Be generous to facts, harsh on speculation."""


async def evaluate_with_llm(
    prompt: str,
    model: str,
    evaluator_name: str
) -> Dict[str, Any]:
    """
    Call an LLM to evaluate and return a 0-100 score with reasoning.
    
    Returns:
        {
            "evaluator": str,
            "model": str,
            "score": int (0-100),
            "reasoning": str
        }
    """
    try:
        result = await cf_client.generate(
            model=model,
            prompt=prompt,
            max_tokens=150,
            temperature=0.3
        )
        
        # cf_client.generate returns a dict with "response" key
        if not result.get("success"):
            return {
                "evaluator": evaluator_name,
                "model": model,
                "score": 50,
                "reasoning": f"Evaluation failed: {result.get('error', 'Unknown error')}"
            }
        
        response = result.get("response", "")
        
        # Parse response for "SCORE: X" and "REASONING: Y"
        lines = response.strip().split("\n")
        score = None
        reasoning = None
        
        for line in lines:
            if line.startswith("SCORE:"):
                score_str = line.replace("SCORE:", "").strip()
                try:
                    score = int(score_str)
                except ValueError:
                    score = 50  # default if parsing fails
            elif line.startswith("REASONING:"):
                reasoning = line.replace("REASONING:", "").strip()
        
        # If full parse didn't work, try to extract from full response
        if score is None:
            if "SCORE:" in response:
                try:
                    score_part = response.split("SCORE:")[1].split("REASONING:")[0].strip()
                    score = int(score_part.split()[0])
                except:
                    score = 50
            else:
                score = 50
        
        if reasoning is None:
            if "REASONING:" in response:
                reasoning = response.split("REASONING:")[-1].strip()
            else:
                reasoning = "Unable to parse evaluation reasoning"
        
        # Clamp score to 0-100
        score = max(0, min(100, score))
        
        return {
            "evaluator": evaluator_name,
            "model": model,
            "score": score,
            "reasoning": reasoning
        }
    
    except Exception as e:
        # Fallback on error
        return {
            "evaluator": evaluator_name,
            "model": model,
            "score": 50,
            "reasoning": f"Evaluation failed: {str(e)}"
        }


async def calculate_ai_confidence_score(
    query: str,
    answer: str,
    signals_by_type: Dict[str, List[Dict[str, Any]]]
) -> Dict[str, Any]:
    """
    Calculate confidence score using 3 AI evaluators with randomly rotated models.
    
    Args:
        query: The original user question
        answer: The AI-generated answer to evaluate
        signals_by_type: Probe results with detected issues
    
    Returns:
        {
            "confidence": float (0.0-1.0),
            "evaluations": List[Dict] (3 evaluator results),
            "explanation": str (combined reasoning)
        }
    """
    # Randomly shuffle models for this query
    models = MODEL_POOL.copy()
    random.shuffle(models)
    
    # Assign shuffled models to evaluators
    factual_model = models[0]
    reasoning_model = models[1]
    risk_model = models[2]
    
    # Format probe signals
    ambiguous_claims = len(signals_by_type.get("ambiguous_claims", []))
    assumptions = len(signals_by_type.get("assumptions", []))
    counterexamples = len(signals_by_type.get("counterexamples", []))
    
    # Build prompts
    factual_prompt = FACTUAL_ACCURACY_PROMPT.format(
        query=query,
        answer=answer,
        ambiguous_claims=ambiguous_claims,
        assumptions=assumptions,
        counterexamples=counterexamples
    )
    
    reasoning_prompt = REASONING_QUALITY_PROMPT.format(
        query=query,
        answer=answer,
        ambiguous_claims=ambiguous_claims,
        assumptions=assumptions,
        counterexamples=counterexamples
    )
    
    risk_prompt = RISK_UNCERTAINTY_PROMPT.format(
        query=query,
        answer=answer,
        ambiguous_claims=ambiguous_claims,
        assumptions=assumptions,
        counterexamples=counterexamples
    )
    
    # Run all 3 evaluations in parallel
    evaluations = await asyncio.gather(
        evaluate_with_llm(factual_prompt, factual_model, "Factual Accuracy"),
        evaluate_with_llm(reasoning_prompt, reasoning_model, "Reasoning Quality"),
        evaluate_with_llm(risk_prompt, risk_model, "Risk & Uncertainty")
    )
    
    # Calculate average score
    total_score = sum(e["score"] for e in evaluations)
    avg_score = total_score / 300.0  # Convert from sum of 0-300 to 0.0-1.0
    
    # Create combined explanation
    explanation_parts = []
    for eval_result in evaluations:
        explanation_parts.append(
            f"**{eval_result['evaluator']}** ({eval_result['score']}/100): {eval_result['reasoning']}"
        )
    
    combined_explanation = " | ".join(explanation_parts)
    
    return {
        "confidence": round(avg_score, 2),
        "evaluations": evaluations,
        "explanation": combined_explanation
    }