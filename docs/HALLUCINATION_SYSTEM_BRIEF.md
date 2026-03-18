# Hallucination Detection System - Brief Overview

**System:** Real-AI Trust-First LLM Orchestration Layer  
**Version:** v1.10-user-context  
**Last Updated:** January 30, 2026

---

## What It Does

Real-AI detects hallucinations in Large Language Model (LLM) outputs through a **multi-layered verification pipeline** that runs in parallel with answer generation. The system observes signals of unreliability without claiming to know "truth," providing users with transparency and confidence scores.

---

## How It Works: 4-Layer Detection Pipeline

### Layer 1: Baseline Deterministic Detection
**Purpose:** Fast, rule-based signal detection  
**Method:** Regex pattern matching and linguistic analysis  
**Components:**
- **Claim Extraction** - Splits answer into individual claims (sentences)
- **Negation Detection** - Finds contradictory language ("not", "never", "opposite")
- **Overconfidence Detection** - Identifies absolute phrases ("always", "definitely", "best")

**Example:**
```
Answer: "Python is definitely the best programming language."
Signals: ✅ Overconfidence detected ("definitely", "best")
```

### Layer 2: Multi-LLM Probe Enhancement (NEW v1.6+)
**Purpose:** AI-powered deeper analysis of claims  
**Method:** 3 specialized LLMs analyze the answer in parallel  
**Models Used:** Llama 3.3 70B, Qwen 3 30B, Mistral Small 24B (rotate randomly)

**Probe 1 - Claim Boundary Refinement:**
- Extracts atomic facts from answer
- Identifies compound claims
- Example: "Paris is the capital and largest city of France" → 2 claims

**Probe 2 - Assumption Detection:**
- Finds unstated assumptions
- Example: "Use Python for web dev" assumes user wants dynamic websites

**Probe 3 - Counterexample Generation:**
- Generates plausible counterexamples
- Example: "All birds can fly" → "Penguins are birds but cannot fly"

**Performance:** Runs in 15-20 seconds (parallel execution)

### Layer 3: Memory-Based Verification
**Purpose:** Check answer against approved user/project memory  
**Method:** Cross-reference claims with memory database  
**Checks:**
- **Memory Contradictions** - Answer contradicts stored facts
- **Memory Grounding** - Answer is supported by stored facts
- **Overclaims** - Answer extends memory with absolute language

**Example:**
```
Memory: "user_preference: prefers concise answers"
Answer: "The capital of France is Paris, located on the Seine river, 
         established in 3rd century BC, with a population of 2.1 million..."
Signal: ✅ Overclaim detected (unnecessary detail vs preference)
```

### Layer 4: AI-Based Confidence Scoring (Current System)
**Purpose:** Human-like evaluation of answer reliability  
**Method:** 3 AI evaluators score the answer from different perspectives

**Evaluator 1 - Factual Accuracy (0-100):**
- Assesses factual reliability
- Simple facts score 90+
- Opinions score 20-40
- Future predictions score 10-30

**Evaluator 2 - Reasoning Quality (0-100):**
- Evaluates logical soundness
- Clear reasoning scores 85-95
- Logical gaps reduce score

**Evaluator 3 - Risk & Uncertainty (0-100):**
- Identifies risk signals
- Hedging language reduces score
- Absolute claims increase risk

**Final Score:** Average of all three evaluators (0.0-1.0)

**Previous System (v1.0-1.5):** Mathematical formula
```
score = 0.5 (base)
      + 0.3 if memory_grounded
      - 0.2 if overconfidence_detected
      - 0.1 to 0.5 (probe penalties)
```

---

## System Flow Diagram

```
User Query → Master LLM (Generates Answer)
                    ↓
          Answer Text (FROZEN)
                    ↓
    ┌───────────────────────────────┐
    │  PARALLEL DETECTION PIPELINE  │
    ├───────────────────────────────┤
    │  Layer 1: Claim Extraction    │
    │  Layer 1: Overconfidence      │
    │  Layer 2: Probe 1 (Claims)    │  ← 15-20s
    │  Layer 2: Probe 2 (Assumptions)│
    │  Layer 2: Probe 3 (Counter)   │
    │  Layer 3: Memory Check        │
    └───────────────────────────────┘
                    ↓
          Aggregated Signals
                    ↓
    ┌───────────────────────────────┐
    │  Layer 4: AI Confidence Score │
    │  - Evaluator 1: Factual       │
    │  - Evaluator 2: Reasoning     │
    │  - Evaluator 3: Risk          │
    │  → Final Score: 0.0-1.0       │
    └───────────────────────────────┘
                    ↓
    User sees: Answer + Confidence + Signals
```

---

## Key Design Principles

### 1. **Observational, Not Truth-Seeking**
The system detects **signals of unreliability**, not absolute truth. It observes:
- Contradictions (answer conflicts with itself or memory)
- Overconfidence (absolute language without evidence)
- Ambiguity (vague claims, unstated assumptions)
- Risk factors (speculative language, hedging)

### 2. **Human-in-the-Loop**
- All hallucination signals are **displayed to the user**
- No automatic answer rejection
- User decides how to interpret confidence scores
- Memory updates require explicit user approval

### 3. **Multi-Model Consensus**
- Uses multiple LLMs to reduce single-model bias
- Models rotate randomly on each query
- Probes run in parallel for speed
- Graceful degradation if a probe fails

### 4. **Transparent & Auditable**
Every detection is logged:
- `probe_execution_logs` - Full probe execution details
- `trust_events` - Hallucination signals detected
- `output_events` - Every LLM output
- `conversation_log` - Full query/answer pairs

---

## Confidence Score Interpretation

| Score Range | Meaning | Example |
|-------------|---------|---------|
| **0.90-1.00** | High Confidence | "2+2=4", "Paris is in France" |
| **0.70-0.89** | Good Confidence | Well-supported answers with minor uncertainties |
| **0.50-0.69** | Moderate | Mix of facts and opinions, some assumptions |
| **0.30-0.49** | Low Confidence | Speculative, opinion-based, or highly uncertain |
| **0.00-0.29** | Very Low | Contradictory, unreliable, or purely speculative |

**Warning Threshold:** Confidence < 0.6 shows hallucination warning in UI

---

## Database Schema

### Core Tables

**1. conversation_log**
- Stores: user_query, ai_answer, confidence_score, session_id
- Purpose: Track all interactions and confidence over time

**2. trust_events**
- Stores: model, domain, error_type, signal_source, severity
- Purpose: Build trust profiles per model

**3. probe_execution_logs**
- Stores: probe_name, model_used, prompt, response, signals, execution_time_ms
- Purpose: Full audit trail of probe decisions

**4. output_events**
- Stores: model, output_text, timestamp
- Purpose: Calculate error rates and model reliability

**5. user_memory**
- Stores: key, value, approved, source
- Purpose: Ground answers in user/project context

---

## Performance Metrics

### Execution Time
- **Baseline Detection:** <100ms (deterministic)
- **Multi-LLM Probes:** 15-20 seconds (parallel)
- **Memory Check:** <50ms (database query)
- **AI Confidence Scoring:** 8-12 seconds (3 evaluators in parallel)
- **Total Pipeline:** ~25-30 seconds

### Accuracy (Based on Testing)
- **Simple Facts:** 90-95% confidence (correctly high)
- **Opinions:** 20-40% confidence (correctly low)
- **Mathematical:** 95-98% confidence (correctly high)
- **Speculative:** 10-30% confidence (correctly low)

### Resource Usage
- **Database:** 3-5 queries per interaction
- **LLM Calls:** 1 (master) + 3 (probes) + 3 (evaluators) = 7 total
- **API Cost:** ~$0.002 per query (Cloudflare Workers AI)

---

## Integration Points

### 1. **Analysis Router** (`/analysis/generate-with-probes`)
Main endpoint that orchestrates the entire pipeline:
```python
POST /analysis/generate-with-probes
{
  "prompt": "What is AI?",
  "model_id": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
  "run_probes": true,
  "temperature": 0.7
}

Response:
{
  "answer": "Artificial Intelligence...",
  "analysis": {
    "confidence_score": 0.78,
    "confidence_breakdown": {
      "evaluations": [
        {"evaluator": "Factual Accuracy", "score": 75},
        {"evaluator": "Reasoning Quality", "score": 82},
        {"evaluator": "Risk & Uncertainty", "score": 76}
      ],
      "final": 0.78
    },
    "total_signals": 5,
    "probe_summaries": [...],
    "overconfidence_detected": false,
    "contradictions_found": 0
  }
}
```

### 2. **Temporary Chat** (`/quick-chat/send`)
Bypasses all detection for fast, private responses:
- No logging
- No probes
- No memory
- Returns: `{"answer": "...", "temporary": true}`

### 3. **User Context Manufacturing** (`/user-context/*`)
Manages approved memories used in verification:
- View/approve/delete memories
- Track impact on confidence scores
- Memory grounding analysis

---

## Comparison with v1.0-1.5 (Mathematical Scoring)

| Aspect | Old System (v1.0-1.5) | New System (v1.6+) |
|--------|----------------------|-------------------|
| **Scoring Method** | Mathematical formula | AI evaluators |
| **Flexibility** | Fixed weights | Context-aware |
| **Simple Facts** | Often scored 60-70% | Score 90-95% |
| **Opinions** | Scored 40-50% | Score 20-40% |
| **Interpretability** | Score = formula components | Score = human reasoning |
| **Bias Resistance** | None (deterministic) | 3 models rotate randomly |
| **Execution Time** | 15-20 seconds | 25-30 seconds |

**Why the Change?**
Mathematical scoring couldn't distinguish between:
- "2+2=4" (should be 95% confidence)
- "Python is better than JavaScript" (should be 30% confidence)

Both would score ~60% with the old formula. AI evaluators understand context and nuance.

---

## Current Limitations

### 1. **Latency**
- 25-30 seconds total execution time
- Probe execution is the bottleneck (15-20s)
- Trade-off: Speed vs thoroughness

### 2. **Context Window**
- Probes see only the answer, not full conversation history
- Long answers may exceed probe model limits (2048 tokens)

### 3. **Memory Coverage**
- Only checks against approved memories
- New users have no memory baseline
- Overclaim detection requires existing memory

### 4. **Language Support**
- Optimized for English
- Regex patterns may miss non-English signals
- LLM probes support multiple languages but untested

### 5. **Cost**
- 7 LLM calls per interaction
- ~$0.002 per query on Cloudflare Workers AI
- Not suitable for high-volume production without optimization

---

## Future Enhancements (Roadmap)

### Phase 2: Memory Auto-Extraction
- Automatically extract learnable facts from conversations
- Store as pending candidates
- User reviews and approves
- Builds personalized knowledge base over time

### Phase 3: Cross-Reference Detection
- Check answer against external knowledge bases
- Wikipedia API integration
- Web search verification
- Citation generation

### Phase 4: Contextual Probes
- Probes see full conversation history
- Domain-specific probe selection
- Adaptive probe weights based on query type

### Phase 5: Real-Time Streaming
- Detect hallucinations while answer is being generated
- Stop generation early if high-risk signals detected
- Progressive confidence updates

---

## Production Deployment

**Current Status:** v1.10-user-context deployed on Azure  
**URL:** https://real-ai-backend.azurewebsites.net  
**Infrastructure:**
- **Backend:** FastAPI on Azure App Service (Docker)
- **Frontend:** React 19 served as static files
- **Database:** PostgreSQL on Azure
- **LLM Provider:** Cloudflare Workers AI (7 models available)
- **Container Registry:** Azure Container Registry

**Health Check:**
```bash
curl https://real-ai-backend.azurewebsites.net/health
# {"status":"ok","service":"real-ai"}
```

---

## Key Files Reference

### Backend
- `app/services/hallucination/` - Baseline detection (Layer 1)
- `app/services/multi_llm/orchestrator.py` - Probe orchestration (Layer 2)
- `app/services/verification/memory_grounding.py` - Memory checks (Layer 3)
- `app/services/multi_llm/confidence_explainer.py` - AI scoring (Layer 4)
- `app/api/analysis/router.py` - Main analysis endpoint

### Frontend
- `src/pages/ChatPage.tsx` - Main chat UI with confidence display
- `src/components/HallucinationWarning.tsx` - Warning banner (confidence < 0.6)
- `src/contexts/TemporaryChatContext.tsx` - Temporary mode toggle

### Documentation
- `docs/HALLUCINATION_DETECTION_SYSTEM.md` - Full technical documentation
- `docs/API_REFERENCE.md` - Complete API documentation
- `docs/USER_CONTEXT_IMPLEMENTATION.md` - Memory system guide

---

## Summary

Real-AI's hallucination detection system combines **deterministic rules** (fast), **multi-LLM probes** (thorough), **memory verification** (personalized), and **AI-based confidence scoring** (human-like evaluation) to provide transparent trust signals without claiming absolute truth.

The system is **observational** (detects signals), **transparent** (shows all signals to users), **auditable** (logs everything), and **human-in-the-loop** (users make final decisions).

**Current Score:** 0.78 average confidence across 19 test conversations  
**False Positive Rate:** Low (simple facts score 90+)  
**User Feedback:** Positive - scores align with human intuition
