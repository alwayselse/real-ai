# Real-AI Hallucination Detection System
## Comprehensive Technical Documentation

**Version:** 0.1.0  
**Last Updated:** January 29, 2026  
**Status:** Active Development

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Hallucination Detection Pipeline](#hallucination-detection-pipeline)
4. [File Structure & Component Roles](#file-structure--component-roles)
5. [Multi-LLM Probe System](#multi-llm-probe-system)
6. [Database Schema](#database-schema)
7. [Confidence Scoring System](#confidence-scoring-system)
8. [API Endpoints](#api-endpoints)
9. [Data Flow Diagrams](#data-flow-diagrams)
10. [Integration Guide](#integration-guide)

---

## 1. System Overview

Real-AI is a **trust-first orchestration layer** for Large Language Models that detects hallucinations through multiple complementary mechanisms:

### Core Principles
- ✅ **No autonomous decisions** - Human approval required for memory updates
- ✅ **Observational only** - System detects signals, not truth
- ✅ **Transparent** - All operations auditable and explainable
- ✅ **Deterministic** - System-owned logic, no hidden LLM calls in verification

### Hallucination Detection Layers

```
┌─────────────────────────────────────────────────────────────┐
│ LAYER 1: Baseline Deterministic Detection                  │
│ - Regex-based claim extraction                             │
│ - Negation marker detection for contradictions             │
│ - Absolute phrase detection for overconfidence             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ LAYER 2: Multi-LLM Probe Enhancement (NEW)                 │
│ - Probe 1: Claim boundary refinement (Llama-3-8b)          │
│ - Probe 2: Assumption detection (Mistral-7b)               │
│ - Probe 3: Counterexample generation (Llama-3-8b)          │
│ - Runs in PARALLEL (~15-20 seconds total)                  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ LAYER 3: Memory-Based Verification                         │
│ - Memory contradiction detection                            │
│ - Memory grounding check                                    │
│ - Overclaim detection (memory + overconfidence)            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ LAYER 4: System-Owned Confidence Scoring                   │
│ - Base score: 0.5                                          │
│ - Memory grounding: +0.3 / -0.2                            │
│ - Overconfidence penalty: -0.2                             │
│ - Multi-LLM penalties: -0.1 to -0.5                        │
│ - Final score: 0.0 - 1.0                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Architecture

### High-Level Components

```
┌──────────────────┐
│  Master LLM      │  ← User-selected model (Gemini, Llama, etc.)
│  (User Choice)   │     Generates the answer
└────────┬─────────┘
         │ Answer Text (FROZEN)
         ↓
┌──────────────────────────────────────────────────────────┐
│                Hallucination Detection Pipeline          │
├──────────────────────────────────────────────────────────┤
│  ┌────────────────┐  ┌────────────────┐  ┌────────────┐ │
│  │ Claim Extract  │  │ Memory Check   │  │ Multi-LLM  │ │
│  │  (Baseline)    │  │  (Baseline)    │  │  (Probes)  │ │
│  └────────────────┘  └────────────────┘  └────────────┘ │
└──────────────────────────────────────────────────────────┘
         ↓                    ↓                    ↓
┌──────────────────────────────────────────────────────────┐
│              Aggregated Signal Reports                   │
│  - Contradictions  - Overclaims  - Ambiguity             │
│  - Assumptions     - Counterexamples                     │
└──────────────────────────────────────────────────────────┘
         ↓
┌──────────────────────────────────────────────────────────┐
│           System-Owned Confidence Calculator             │
│  Deterministic formula: Base + Signals - Penalties       │
└──────────────────────────────────────────────────────────┘
         ↓
┌──────────────────────────────────────────────────────────┐
│             Database (Audit Trail + Logs)                │
│  - Trust Events  - Probe Logs  - Memory Candidates       │
└──────────────────────────────────────────────────────────┘
```

---

## 3. Hallucination Detection Pipeline

### Step-by-Step Execution Flow

#### **Phase 1: Master LLM Generation**

1. **Prompt Assembly** (`app/services/prompt_assembly.py`)
   - Assembles user query with context
   - Includes approved memory
   - Adds trust context (observational)
   - Injects trust nudges (advisory)

2. **Master LLM Call** (`app/services/llm_providers/`)
   - User selects model (Gemini/Cloudflare)
   - Generates answer
   - **Answer is FROZEN** - no modifications after generation

#### **Phase 2: Baseline Hallucination Detection**

3. **Claim Extraction** (`app/services/hallucination/claim_extraction.py`)
   ```python
   # Role: Parse answer into individual claims
   # Method: Regex sentence splitting
   # Output: List[Claim] with text, start/end indices
   ```

4. **Overconfidence Detection** (`app/services/verification/overconfidence.py`)
   ```python
   # Role: Detect absolute/overconfident language
   # Method: Regex pattern matching
   # Patterns: "always", "never", "guaranteed", "objectively", etc.
   # Output: OverconfidenceReport with detected phrases
   ```

5. **Memory Grounding Check** (`app/services/verification/memory_grounding.py`)
   ```python
   # Role: Check if answer references approved memory
   # Method: String matching against memory values
   # Output: MemoryGroundingReport with matched/unmatched keys
   ```

6. **Memory Contradiction Detection** (`app/services/hallucination/memory_contradiction.py`)
   ```python
   # Role: Detect claims contradicting approved memory
   # Method: Memory overlap + negation marker detection
   # Negation markers: " not ", " never ", " no ", " isn't ", etc.
   # Output: MemoryContradictionReport
   ```

7. **Overclaim Detection** (`app/services/hallucination/overclaim.py`)
   ```python
   # Role: Detect claims extending memory with absolute language
   # Method: Memory overlap + overconfidence phrases
   # Output: OverclaimReport
   ```

#### **Phase 3: Multi-LLM Probe Enhancement**

8. **Parallel Probe Execution** (`app/services/multi_llm/orchestrator.py`)
   
   **Probe 1: Claim Refinement** (`app/services/multi_llm/claim_refinement.py`)
   ```python
   # Model: @cf/meta/llama-3-8b-instruct
   # Role: Refine claim boundaries, detect ambiguity
   # Input: Full answer text
   # Prompt: Identifies compound claims, vague phrasing
   # Output: ClaimRefinementSignal with ambiguity_score (0-1)
   # Confidence Penalty: -0.1 × ambiguity_score per claim
   ```

   **Probe 2: Assumption Detection** (`app/services/multi_llm/assumption_detection.py`)
   ```python
   # Model: @cf/mistral/mistral-7b-instruct-v0.1
   # Role: Identify unstated assumptions and logical gaps
   # Input: Full answer text
   # Prompt: Extracts implicit prerequisites and assumptions
   # Output: AssumptionSignal with assumption_text
   # Confidence Penalty: -0.15 per assumption
   ```

   **Probe 3: Counterexample Generation** (`app/services/multi_llm/counterexample_generation.py`)
   ```python
   # Model: @cf/meta/llama-3-8b-instruct
   # Role: Generate plausible scenarios where claims fail
   # Input: Full answer text
   # Prompt: Creates edge cases and alternative scenarios
   # Output: CounterexampleSignal with counterexample_text
   # Confidence Penalty: -0.20 per counterexample
   ```

   **Execution Details:**
   - All 3 probes run **simultaneously** using `asyncio.gather()`
   - Total time: 15-20 seconds (vs 45+ sequential)
   - Graceful degradation: if 1 probe fails, others continue
   - Each probe generates structured signals, not truth judgments

#### **Phase 4: Confidence Scoring**

9. **Confidence Calculation** (`app/services/verification/confidence.py`)
   ```python
   # Formula:
   score = 0.5  # Base
   
   # Memory grounding
   if memory_grounded:
       score += 0.3
   else:
       score -= 0.2
   
   # Overconfidence penalty
   if overconfidence_detected:
       score -= 0.2
   
   # Multi-LLM penalties (from orchestrator.py)
   score -= confidence_penalty_from_probes
   
   # Clamp to [0.0, 1.0]
   score = max(0.0, min(1.0, score))
   ```

#### **Phase 5: Logging & Storage**

10. **Trust Event Recording** (`app/services/trust_map/record.py`)
    ```python
    # When: Hallucination signals detected
    # Stores: model, domain, error_type, signal_source
    # Table: trust_events
    ```

11. **Probe Log Storage** (`app/services/multi_llm/orchestrator.py`)
    ```python
    # Stores: Full probe execution details
    # - Prompt sent to probe
    # - Raw LLM response
    # - Extracted signals (JSON)
    # - Execution time, reasoning summary
    # Table: probe_execution_logs
    ```

12. **Output Event Recording** (`app/services/trust_map/output_record.py`)
    ```python
    # Stores: Every LLM output event
    # Purpose: Calculate error rates
    # Table: output_events
    ```

---

## 4. File Structure & Component Roles

### Core Hallucination Detection Services

```
app/services/hallucination/
├── __init__.py                    # Module init
├── claim_extraction.py            # BASELINE: Extract claims from answer
│   └── extract_claims(text) -> ClaimExtractionReport
│       • Uses regex sentence splitting
│       • No LLM calls
│       • Deterministic
│
├── memory_contradiction.py        # BASELINE: Detect memory contradictions
│   └── check_memory_contradictions(claims, memory)
│       • Checks claims vs approved memory
│       • Uses negation markers: " not ", " never ", etc.
│       • Returns: MemoryContradictionReport
│
├── overclaim.py                   # BASELINE: Detect memory overclaims
│   └── classify_overclaims(claims, memory, overconfidence)
│       • Finds claims extending memory with absolute language
│       • Combines memory overlap + overconfidence signals
│       • Returns: OverclaimReport
│
├── report.py                      # Aggregator
│   └── build_hallucination_report(contradictions, overclaims)
│       • Combines all hallucination signals
│       • No analysis, pure aggregation
│
└── schemas.py                     # Data models
    ├── Claim                      # Single claim: text, indices, type
    ├── ClaimExtractionReport      # List of claims
    ├── MemoryContradiction        # Contradiction signal
    ├── MemoryContradictionReport  # List of contradictions
    ├── Overclaim                  # Overclaim signal
    ├── OverclaimReport            # List of overclaims
    └── HallucinationReport        # Aggregated report
```

### Verification Services

```
app/services/verification/
├── __init__.py
├── overconfidence.py              # BASELINE: Detect overconfident language
│   └── detect_overconfidence(text) -> OverconfidenceReport
│       • Regex pattern matching
│       • Patterns: r"\balways\b", r"\bnever\b", r"\bguaranteed\b"
│       • Returns phrases with positions
│
├── memory_grounding.py            # BASELINE: Check memory grounding
│   └── check_memory_grounding(text, memory)
│       • String matching: does answer reference memory?
│       • Returns matched/unmatched memory keys
│       • Returns: MemoryGroundingReport
│
├── confidence.py                  # SYSTEM-OWNED: Calculate confidence
│   └── compute_confidence_score(overconfidence, memory_grounding)
│       • Base: 0.5
│       • Memory grounding: +0.3 or -0.2
│       • Overconfidence: -0.2
│       • Clamps to [0.0, 1.0]
│       • Returns: ConfidenceScoreReport
│
├── report.py                      # Aggregator
│   └── build_verification_report(overconfidence, grounding, confidence)
│       • Combines verification signals
│
└── schemas.py                     # Data models
    ├── OverconfidenceSignal       # Single overconfidence phrase
    ├── OverconfidenceReport       # List of signals
    ├── MemoryGroundingReport      # Grounding status + keys
    ├── ConfidenceScoreReport      # Score + breakdown
    └── VerificationReport         # Aggregated report
```

### Multi-LLM Probe System (NEW)

```
app/services/multi_llm/
├── __init__.py                    # Module init
│
├── cf_client.py                   # Cloudflare API client
│   └── CloudflareClient
│       • Async HTTP client for CF Workers AI
│       • generate(model, prompt, max_tokens, temperature)
│       • Returns: {response, execution_time_ms, success, error}
│
├── schemas.py                     # Probe data models
│   ├── ProbeSignal               # Base signal class
│   ├── ClaimRefinementSignal     # + ambiguity_score
│   ├── AssumptionSignal          # + assumption_text
│   ├── CounterexampleSignal      # + counterexample_text
│   ├── ProbeReport               # Full probe execution report
│   └── MultiLLMAnalysisResult    # Aggregated results from all probes
│
├── claim_refinement.py            # PROBE 1: Claim boundary refinement
│   ├── Model: @cf/meta/llama-3-8b-instruct
│   ├── run_claim_refinement_probe(answer_text, request_id)
│   │   • Sends prompt to detect ambiguous claims
│   │   • Parses response into ClaimRefinementSignals
│   │   • Each signal has ambiguity_score (0-1)
│   │   • Returns: ProbeReport
│   │
│   └── parse_claim_refinement_response(raw_response)
│       • Extracts: CLAIM, REASON, AMBIGUITY fields
│       • Returns: List[ClaimRefinementSignal]
│
├── assumption_detection.py        # PROBE 2: Unstated assumptions
│   ├── Model: @cf/mistral/mistral-7b-instruct-v0.1
│   ├── run_assumption_detection_probe(answer_text, request_id)
│   │   • Identifies implicit assumptions
│   │   • Detects logical prerequisites
│   │   • Returns: ProbeReport
│   │
│   └── parse_assumption_response(raw_response)
│       • Extracts: CLAIM, ASSUMPTION, REASON fields
│       • Returns: List[AssumptionSignal]
│
├── counterexample_generation.py   # PROBE 3: Counterexample generation
│   ├── Model: @cf/meta/llama-3-8b-instruct
│   ├── run_counterexample_generation_probe(answer_text, request_id)
│   │   • Generates plausible alternative scenarios
│   │   • Identifies edge cases
│   │   • Returns: ProbeReport
│   │
│   └── parse_counterexample_response(raw_response)
│       • Extracts: CLAIM, COUNTEREXAMPLE, REASON fields
│       • Returns: List[CounterexampleSignal]
│
└── orchestrator.py                # PARALLEL EXECUTION
    ├── run_all_probes_parallel(answer_text, request_id)
    │   • Uses asyncio.gather() for parallel execution
    │   • Runs all 3 probes simultaneously
    │   • Graceful degradation on probe failure
    │   • Returns: MultiLLMAnalysisResult
    │
    ├── calculate_confidence_penalty(probe_reports)
    │   • Ambiguous claims: -0.1 × ambiguity_score each
    │   • Assumptions: -0.15 per assumption
    │   • Counterexamples: -0.20 per counterexample
    │   • Max penalty: -0.5 (50% reduction cap)
    │
    ├── save_probe_reports_to_db(db, probe_reports, request_id)
    │   • Saves full transparency logs to database
    │   • Table: probe_execution_logs
    │
    └── analyze_with_probes(db, answer_text, request_id)
        • Main entry point
        • Runs probes + saves logs
        • Returns: MultiLLMAnalysisResult
```

### Master LLM Layer

```
app/services/llm_providers/
├── __init__.py
├── base.py                        # Abstract provider interface
│   ├── BaseLLMProvider            # ABC for all providers
│   │   ├── get_provider_name()
│   │   ├── get_available_models()
│   │   ├── get_model_display_name(model_id)
│   │   ├── validate_api_key()
│   │   └── generate(prompt, model, temp, max_tokens)
│   │
│   └── LLMResponse                # Standardized response format
│       ├── text: str
│       ├── model: str
│       ├── provider: str
│       ├── execution_time_ms: int
│       ├── success: bool
│       └── error: Optional[str]
│
├── gemini.py                      # Google Gemini provider
│   └── GeminiProvider
│       • Models: gemini-2.5-flash-lite, gemini-3-flash-preview
│       • Uses google-genai SDK
│       • Async generation
│
├── cloudflare.py                  # Cloudflare Workers AI provider
│   └── CloudflareProvider
│       • Models: Llama 3.1, Mistral 7B, Phi-2, etc.
│       • Free tier compatible
│       • Async HTTP with aiohttp
│
└── registry.py                    # Provider registry
    └── ProviderRegistry
        ├── register_provider(provider)
        ├── get_provider(name)
        ├── get_all_available_models()
        ├── get_provider_for_model(model_id)  # Auto-detect
        └── generate(prompt, model_id, provider_name)
```

### Supporting Services

```
app/services/
├── prompt_assembly.py             # Prompt builder
│   └── assemble_prompt(db, user_query, project_id, session_id, model, domain)
│       • Assembles: System prompt + Memory + Trust context + Query
│       • Injects trust nudges (advisory)
│       • Pure assembly, no LLM calls
│
├── memory_retrieval.py            # Memory fetcher
│   └── get_effective_memory(db, project_id, session_id)
│       • Hierarchy: Project > User > Session
│       • Returns only approved memory
│
├── trust_context.py               # Trust context builder
│   └── get_trust_context(db, model_name, domain)
│       • Fetches historical trust events
│       • Calculates error rates
│       • Returns observational data only
│
└── llm_adapter.py                 # Legacy compatibility wrapper
    ├── call_llm_raw(prompt, model, provider)  # Sync wrapper
    └── call_llm_async(prompt, model, provider)  # Async call
```

### Trust Map Services

```
app/services/trust_map/
├── record.py                      # Trust event recorder
│   └── record_trust_event(db, project_id, model, domain, error_type)
│       • Stores single trust event
│       • When: Hallucination signals detected
│
├── output_record.py               # Output event recorder
│   └── record_output_event(db, project_id, model, domain)
│       • Stores every LLM output
│       • Purpose: Calculate error rates
│
├── rates.py                       # Trust rate calculator
│   └── compute_trust_rates(db, project_id, window)
│       • Calculates: error_count / output_count
│       • Windows: last_24h, last_7d, last_30d, all_time
│
├── aggregate.py                   # Trust event aggregator
│   └── aggregate_trust_events(db, project_id, window)
│       • Groups by: model × domain × error_type
│
├── summaries.py                   # Trust summary builder
│   └── build_trust_summaries(rates_window)
│       • Human-readable summaries
│
├── nudges.py                      # Trust nudge generator
│   └── generate_trust_nudges(trust_context)
│       • Advisory suggestions based on history
│       • High error rate → "Use extra care"
│       • Low stability → "Acknowledge uncertainty"
│
├── warnings.py                    # Trust warning generator
│   └── generate_trust_warnings(trust_context)
│       • User-visible warnings
│
└── schemas.py                     # Data models
    ├── TrustRate
    ├── TrustRateWindow
    └── TrustSummary
```

### Learning Services

```
app/services/learning/
├── claim_diff.py                  # User correction processor
│   └── diff_claim_with_correction(claim_text, user_comment)
│       • Extracts what user rejected
│       • Returns: ClaimDiff
│
├── memory_candidate.py            # Memory candidate extractor
│   └── extract_memory_candidate(diff, scope)
│       • Creates proposed memory from corrections
│       • Filters out absolute language
│       • Returns: MemoryCandidate (not approved)
│
└── schemas.py                     # Data models
    ├── ClaimDiff
    └── MemoryCandidate
```

---

## 5. Multi-LLM Probe System

### Detailed Probe Architecture

#### Probe Execution Flow

```
User Request
    ↓
Master LLM generates answer (frozen)
    ↓
┌──────────────────────────────────────────────────────────┐
│          Parallel Probe Execution (asyncio)              │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────┐│
│  │ Probe 1         │  │ Probe 2         │  │ Probe 3  ││
│  │ Llama-3-8b      │  │ Mistral-7b      │  │ Llama-3  ││
│  │ Claim Refine    │  │ Assumptions     │  │ Counter  ││
│  │ ~8-11s          │  │ ~12-20s         │  │ ~14-17s  ││
│  └────────┬────────┘  └────────┬────────┘  └─────┬────┘│
│           │                    │                  │     │
│           └────────────────────┴──────────────────┘     │
│                              ↓                          │
│                    All complete in ~20s                 │
└──────────────────────────────────────────────────────────┘
    ↓
Parse responses into structured signals
    ↓
Calculate confidence penalty
    ↓
Save to database (full audit trail)
    ↓
Return MultiLLMAnalysisResult
```

#### Probe 1: Claim Refinement Details

**Model:** `@cf/meta/llama-3-8b-instruct`  
**Temperature:** 0.2 (low for consistency)  
**Max Tokens:** 800

**Prompt Structure:**
```
You are analyzing an AI-generated answer for claim boundary clarity.

Your job is to identify claims that are ambiguous, compound, or unclear.

DO NOT judge if claims are true or false.
DO NOT provide confidence scores about correctness.
ONLY identify structural issues with claims.

Answer to analyze:
{answer_text}

For each problematic claim, output EXACTLY this format:
CLAIM: [the claim text]
REASON: [why it's ambiguous/compound/unclear]
AMBIGUITY: [0.0-1.0 score]
```

**Output Processing:**
- Regex extraction: `CLAIM:`, `REASON:`, `AMBIGUITY:` fields
- Validates ambiguity score is in [0.0, 1.0] range
- Creates `ClaimRefinementSignal` objects
- Each signal includes original claim text + ambiguity score

**Confidence Impact:**
```python
penalty = 0.0
for signal in claim_refinement_signals:
    penalty += signal.ambiguity_score * 0.1
# Max 0.1 penalty per ambiguous claim
```

#### Probe 2: Assumption Detection Details

**Model:** `@cf/mistral/mistral-7b-instruct-v0.1`  
**Temperature:** 0.2  
**Max Tokens:** 800

**Prompt Structure:**
```
You are analyzing an AI-generated answer for unstated assumptions.

Your job is to identify implicit assumptions and logical prerequisites.

DO NOT judge if the answer is correct.
DO NOT evaluate truth or factuality.
ONLY identify what the answer assumes without stating.

Answer to analyze:
{answer_text}

For each unstated assumption, output EXACTLY this format:
CLAIM: [the claim that makes an assumption]
ASSUMPTION: [what is being assumed]
REASON: [why this is an assumption]
```

**Output Processing:**
- Regex extraction: `CLAIM:`, `ASSUMPTION:`, `REASON:` fields
- Creates `AssumptionSignal` objects
- Fixed confidence: 0.7 per assumption

**Confidence Impact:**
```python
penalty = len(assumption_signals) * 0.15
# 0.15 penalty per assumption
```

#### Probe 3: Counterexample Generation Details

**Model:** `@cf/meta/llama-3-8b-instruct` (replaced deprecated Qwen)  
**Temperature:** 0.3 (higher for creative counterexamples)  
**Max Tokens:** 800

**Prompt Structure:**
```
You are analyzing an AI-generated answer for potential counterexamples.

Your job is to generate plausible scenarios where claims might not hold.

DO NOT judge if claims are true or false.
DO NOT evaluate correctness.
ONLY generate reasonable alternative scenarios.

Answer to analyze:
{answer_text}

For each claim with potential counterexamples, output:
CLAIM: [the claim to test]
COUNTEREXAMPLE: [plausible scenario where this fails]
REASON: [why this counterexample is relevant]
```

**Output Processing:**
- Regex extraction: `CLAIM:`, `COUNTEREXAMPLE:`, `REASON:` fields
- Creates `CounterexampleSignal` objects
- Fixed confidence: 0.6 per counterexample

**Confidence Impact:**
```python
penalty = len(counterexample_signals) * 0.20
# 0.20 penalty per counterexample (highest impact)
```

#### Total Confidence Penalty Calculation

```python
def calculate_confidence_penalty(probe_reports):
    penalty = 0.0
    
    for report in probe_reports:
        if not report.success:
            continue
        
        if report.probe_name == "claim_refinement":
            for signal in report.extracted_signals:
                penalty += signal.ambiguity_score * 0.1
        
        elif report.probe_name == "assumption_detection":
            penalty += report.signal_count * 0.15
        
        elif report.probe_name == "counterexample_generation":
            penalty += report.signal_count * 0.20
    
    # Cap at 0.5 (can't reduce confidence by more than 50%)
    return min(penalty, 0.5)
```

### Probe Performance Metrics

Based on test runs with 3 different answer types:

| Test Case | Probe 1 | Probe 2 | Probe 3 | Total | Penalty | Time |
|-----------|---------|---------|---------|-------|---------|------|
| Overconfident Claims | 3 signals | 4 signals | 4 signals | 11 | -0.50 | ~17s |
| Unstated Assumptions | 3 signals | 6 signals | 4 signals | 13 | -0.50 | ~17s |
| Absolute Language | 1 signal | 3 signals | 3 signals | 7 | -0.50 | ~14s |

**Average:** ~10 signals per answer, -0.50 penalty, ~16 seconds execution

---

## 6. Database Schema

### Hallucination-Related Tables

#### `trust_events`
```sql
CREATE TABLE trust_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name VARCHAR NOT NULL,      -- Which LLM model
    domain VARCHAR NOT NULL,           -- Domain/task type
    error_type VARCHAR NOT NULL,       -- Type of hallucination
    signal_source VARCHAR NOT NULL,    -- Which detector found it
    request_id VARCHAR,                -- Link to specific request
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_model_domain (model_name, domain)
);
```

**Purpose:** Track historical hallucination events for trust scoring  
**Populated by:** `app/services/trust_map/record.py`  
**Used by:** Trust rate calculations, trust context generation

**Example rows:**
```
| model_name    | domain        | error_type          | signal_source      |
|---------------|---------------|---------------------|--------------------|
| gemini-3-flash| tech          | memory_contradiction| baseline_detector  |
| llama-3-8b    | general       | overclaim           | baseline_detector  |
| gemini-3-flash| tech          | assumption          | probe_2_mistral    |
```

#### `probe_execution_logs`
```sql
CREATE TABLE probe_execution_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id VARCHAR NOT NULL,       -- Links to specific answer
    probe_name VARCHAR NOT NULL,       -- "claim_refinement", etc.
    model_used VARCHAR NOT NULL,       -- "@cf/meta/llama-3-8b-instruct"
    
    -- Full audit trail
    prompt_sent TEXT NOT NULL,         -- Exact prompt sent to probe
    raw_response TEXT NOT NULL,        -- Raw LLM response
    
    -- Metrics
    execution_time_ms INTEGER NOT NULL,
    signal_count INTEGER DEFAULT 0,
    
    -- Summary
    reasoning_summary TEXT,            -- Human-readable summary
    extracted_signals TEXT,            -- JSON array of signals
    
    -- Status
    success VARCHAR NOT NULL,          -- "true" or "false"
    error_message TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_request (request_id)
);
```

**Purpose:** Full transparency log of probe executions  
**Populated by:** `app/services/multi_llm/orchestrator.py::save_probe_reports_to_db()`  
**Used by:** API endpoints for probe report retrieval, debugging

**Example row:**
```json
{
    "request_id": "req-12345",
    "probe_name": "claim_refinement",
    "model_used": "@cf/meta/llama-3-8b-instruct",
    "execution_time_ms": 8885,
    "signal_count": 3,
    "reasoning_summary": "Detected 3 ambiguous claims with avg ambiguity 0.80",
    "extracted_signals": "[{\"signal_type\":\"ambiguous_claim\",\"claim_text\":\"...\",\"ambiguity_score\":0.8}]",
    "success": "true"
}
```

#### `output_events`
```sql
CREATE TABLE output_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    model VARCHAR NOT NULL,
    domain VARCHAR NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_project_model (project_id, model, domain)
);
```

**Purpose:** Track every LLM output for error rate calculations  
**Formula:** `error_rate = trust_events / output_events`

#### `user_corrections`
```sql
CREATE TABLE user_corrections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    claim_text TEXT NOT NULL,
    claim_index INTEGER NOT NULL,
    user_comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_project (project_id)
);
```

**Purpose:** Store user corrections for learning  
**Used by:** `app/services/learning/` to generate memory candidates

#### `memory_candidates`
```sql
CREATE TABLE memory_candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    scope VARCHAR NOT NULL,           -- "user" | "project"
    source_claim TEXT NOT NULL,
    approved BOOLEAN DEFAULT FALSE,
    rejected BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP,
    
    INDEX idx_project (project_id)
);
```

**Purpose:** Store proposed learnings (awaiting human approval)  
**Generated by:** `app/services/learning/memory_candidate.py`

---

## 7. Confidence Scoring System

### Complete Formula

```python
def calculate_final_confidence(
    memory_grounding: MemoryGroundingReport,
    overconfidence: OverconfidenceReport,
    multi_llm_penalty: float
) -> float:
    # Base confidence
    score = 0.5
    
    # Memory grounding component
    if memory_grounding.grounded:
        score += 0.3  # Answer references approved memory
    else:
        score -= 0.2  # No memory grounding
    
    # Overconfidence penalty (baseline detector)
    if overconfidence.detected:
        score -= 0.2  # Absolute language detected
    
    # Multi-LLM probe penalty (NEW)
    score -= multi_llm_penalty  # Max: -0.5
    
    # Clamp to valid range
    return max(0.0, min(1.0, score))
```

### Score Interpretation

| Score Range | Interpretation | Signal Count (Typical) |
|-------------|----------------|------------------------|
| 0.8 - 1.0   | High confidence | 0-2 signals, well-grounded |
| 0.6 - 0.8   | Moderate confidence | 3-5 signals, some issues |
| 0.4 - 0.6   | Low confidence | 6-8 signals, multiple issues |
| 0.2 - 0.4   | Very low confidence | 9-12 signals, serious concerns |
| 0.0 - 0.2   | Extremely low | 13+ signals, not trustworthy |

### Component Breakdown

**Example calculation for overconfident answer:**

```python
# Base
score = 0.5

# Memory grounding: Not grounded
score -= 0.2  # Now: 0.3

# Overconfidence: "always", "never" detected
score -= 0.2  # Now: 0.1

# Multi-LLM probes:
# - 3 ambiguous claims (0.8 avg) = -0.24
# - 4 assumptions = -0.60 → capped at -0.5
# - 4 counterexamples = -0.80 → capped at -0.5
# Total probe penalty: -0.5 (capped)
score -= 0.5  # Now: -0.4

# Clamp to [0.0, 1.0]
score = 0.0  # Final score

# Components returned:
{
    "base": 0.5,
    "memory_grounding": -0.2,
    "overconfidence_penalty": -0.2,
    "multi_llm_penalty": -0.5,
    "final": 0.0
}
```

---

## 8. API Endpoints

### Hallucination Analysis Endpoints

Currently in development. Planned endpoints:

```python
# POST /llm/generate-with-analysis
# Generate text with full hallucination analysis
Request:
{
    "prompt": "Explain neural networks",
    "model_id": "gemini-3-flash-preview",
    "project_id": 123,
    "session_id": "sess-456",
    "domain": "tech",
    "run_probes": true  # Enable multi-LLM analysis
}

Response:
{
    "answer": "Neural networks are...",
    "model": "gemini-3-flash-preview",
    "execution_time_ms": 3500,
    "analysis": {
        "confidence_score": 0.45,
        "confidence_breakdown": {
            "base": 0.5,
            "memory_grounding": -0.2,
            "overconfidence_penalty": -0.2,
            "multi_llm_penalty": -0.35
        },
        "signals_detected": 8,
        "probe_summary": {
            "claim_refinement": 2,
            "assumption_detection": 3,
            "counterexample_generation": 3
        }
    },
    "request_id": "req-789"
}

# GET /analysis/{request_id}/summary
# Get compact analysis summary
Response:
{
    "request_id": "req-789",
    "probes_executed": 3,
    "total_signals": 8,
    "confidence_impact": -0.35,
    "probe_summaries": [
        {"name": "claim_refinement", "signals": 2},
        {"name": "assumption_detection", "signals": 3},
        {"name": "counterexample_generation", "signals": 3}
    ]
}

# GET /analysis/{request_id}/probe-reports
# Get full probe execution logs (transparency)
Response:
[
    {
        "probe_name": "claim_refinement",
        "model_used": "@cf/meta/llama-3-8b-instruct",
        "execution_time_ms": 8885,
        "prompt_sent": "You are analyzing...",
        "raw_response": "CLAIM: Neural networks always...",
        "reasoning_summary": "Detected 2 ambiguous claims",
        "signals": [
            {
                "signal_type": "ambiguous_claim",
                "claim_text": "Neural networks always work better",
                "reason": "Ambiguous scope of 'always'",
                "confidence": 0.8,
                "ambiguity_score": 0.8
            }
        ]
    }
]

# GET /trust/rates/{project_id}
# Get trust rates for error tracking
Response:
{
    "window": "last_7d",
    "rates": [
        {
            "model": "gemini-3-flash",
            "domain": "tech",
            "error_type": "overclaim",
            "error_count": 5,
            "output_count": 20,
            "rate": 0.25
        }
    ]
}
```

---

## 9. Data Flow Diagrams

### Complete Hallucination Detection Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER REQUEST                            │
│  "Explain how neural networks work"                             │
└────────────────────────┬────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│                    PROMPT ASSEMBLY                              │
│  app/services/prompt_assembly.py                                │
│  • Fetch approved memory (project > user > session)             │
│  • Add trust context (observational)                            │
│  • Inject trust nudges (advisory)                               │
│  • Combine: SYSTEM + MEMORY + TRUST + TASK                      │
└────────────────────────┬────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│                    MASTER LLM CALL                              │
│  app/services/llm_providers/registry.py                         │
│  • User-selected model (Gemini/Cloudflare)                      │
│  • Generate answer (2-4 seconds)                                │
│  • Answer is FROZEN (no modifications)                          │
└────────────────────────┬────────────────────────────────────────┘
                         ↓
                    [ANSWER TEXT]
                         ↓
        ┌────────────────┴────────────────┐
        ↓                                  ↓
┌──────────────────────┐        ┌──────────────────────┐
│  BASELINE DETECTION  │        │  MULTI-LLM PROBES    │
│  (Deterministic)     │        │  (Parallel)          │
└──────────────────────┘        └──────────────────────┘
        ↓                                  ↓
┌──────────────────────┐        ┌──────────────────────┐
│ Claim Extraction     │        │ Probe 1: Llama-3     │
│ Overconfidence       │        │ Probe 2: Mistral     │
│ Memory Grounding     │        │ Probe 3: Llama-3     │
│ Contradictions       │        │ ~15-20s total        │
│ Overclaims           │        └──────────┬───────────┘
└──────────┬───────────┘                   ↓
           ↓                    ┌──────────────────────┐
┌──────────────────────┐        │ Parse Probe Responses│
│ Baseline Reports:    │        │ • Claim refinement   │
│ • Overconfidence     │        │ • Assumptions        │
│ • Memory grounding   │        │ • Counterexamples    │
│ • Contradictions     │        └──────────┬───────────┘
│ • Overclaims         │                   ↓
└──────────┬───────────┘        ┌──────────────────────┐
           │                    │ Calculate Penalty    │
           │                    │ probe_penalty <= 0.5 │
           │                    └──────────┬───────────┘
           │                               ↓
           └───────────────┬───────────────┘
                           ↓
           ┌────────────────────────────────────┐
           │   CONFIDENCE SCORE CALCULATION     │
           │   app/services/verification/       │
           │   confidence.py                    │
           │                                    │
           │   score = 0.5                      │
           │   + memory_grounding (+0.3/-0.2)   │
           │   - overconfidence (-0.2)          │
           │   - multi_llm_penalty (-0.5 max)   │
           │   = final_score [0.0 - 1.0]        │
           └─────────────────┬──────────────────┘
                             ↓
           ┌────────────────────────────────────┐
           │      DATABASE STORAGE              │
           │                                    │
           │  trust_events                      │
           │  output_events                     │
           │  probe_execution_logs              │
           └─────────────────┬──────────────────┘
                             ↓
           ┌────────────────────────────────────┐
           │      RETURN TO USER                │
           │                                    │
           │  • Answer text                     │
           │  • Confidence score                │
           │  • Signal summaries                │
           │  • Request ID (for detailed logs)  │
           └────────────────────────────────────┘
```

---

## 10. Integration Guide

### How to Use the Hallucination Detection System

#### Basic Integration (Baseline Only)

```python
from sqlalchemy.orm import Session
from app.services.hallucination.claim_extraction import extract_claims
from app.services.hallucination.memory_contradiction import check_memory_contradictions
from app.services.verification.overconfidence import detect_overconfidence
from app.services.verification.confidence import compute_confidence_score
from app.services.verification.memory_grounding import check_memory_grounding
from app.services.memory_retrieval import get_effective_memory

def analyze_answer_baseline(db: Session, answer: str, project_id: int):
    """Basic hallucination detection without multi-LLM probes."""
    
    # 1. Get approved memory
    memory = get_effective_memory(db, project_id=str(project_id))
    
    # 2. Extract claims
    claims_report = extract_claims(answer)
    
    # 3. Detect overconfidence
    overconfidence_report = detect_overconfidence(answer)
    
    # 4. Check memory grounding
    grounding_report = check_memory_grounding(answer, {"project": memory})
    
    # 5. Check contradictions
    contradictions = check_memory_contradictions(
        claims_report.claims, 
        {"project": memory}
    )
    
    # 6. Calculate confidence
    confidence_report = compute_confidence_score(
        overconfidence_report,
        grounding_report
    )
    
    return {
        "confidence": confidence_report.score,
        "contradictions": len(contradictions.contradictions),
        "overconfidence_detected": overconfidence_report.detected,
        "grounded": grounding_report.grounded
    }
```

#### Advanced Integration (With Multi-LLM Probes)

```python
from app.services.multi_llm.orchestrator import analyze_with_probes

async def analyze_answer_full(db: Session, answer: str, request_id: str):
    """Full hallucination detection with multi-LLM probes."""
    
    # Run all probes in parallel + save logs
    result = await analyze_with_probes(db, answer, request_id)
    
    # Get baseline detection results
    # ... (same as above)
    
    # Combine baseline + probe penalties
    final_confidence = baseline_confidence - result.confidence_penalty
    
    return {
        "confidence": max(0.0, final_confidence),
        "total_signals": result.total_signals,
        "probe_reports": [
            {
                "probe": r.probe_name,
                "signals": r.signal_count,
                "summary": r.reasoning_summary
            }
            for r in result.probe_reports
        ],
        "request_id": result.request_id
    }
```

#### Retrieving Probe Logs for Transparency

```python
from app.db.models.probe_execution_log import ProbeExecutionLog
import json

def get_probe_transparency_report(db: Session, request_id: str):
    """Get full transparency report for a specific request."""
    
    logs = db.query(ProbeExecutionLog).filter(
        ProbeExecutionLog.request_id == request_id
    ).all()
    
    return [
        {
            "probe_name": log.probe_name,
            "model_used": log.model_used,
            "execution_time_ms": log.execution_time_ms,
            "prompt_sent": log.prompt_sent,
            "raw_response": log.raw_response,
            "signals": json.loads(log.extracted_signals),
            "reasoning": log.reasoning_summary,
            "success": log.success == "true"
        }
        for log in logs
    ]
```

---

## Testing

### Test Files

```
backend/
├── test_cf_connection.py          # Test Cloudflare API connection
├── test_master_llm.py              # Test all LLM providers
├── test_probes.py                  # Test multi-LLM probes
└── test_api.py                     # Test REST API endpoints
```

### Running Tests

```bash
# Test Cloudflare connection
python test_cf_connection.py

# Test master LLM layer
python test_master_llm.py

# Test all probes in parallel
python test_probes.py

# Test API endpoints (requires server running)
python test_api.py
```

---

## Appendix

### Key Design Decisions

1. **System-Owned Confidence**: Confidence scores are calculated deterministically by system logic, not by asking LLMs "how confident are you?"

2. **Parallel Probe Execution**: All 3 probes run simultaneously to minimize latency (~15-20s vs 45+ sequential)

3. **Probe Models Selection**: 
   - Llama-3-8b: Fast, reliable, good for structured tasks
   - Mistral-7b: Different architecture for diversity
   - Originally Qwen (deprecated) → replaced with Llama-3-8b

4. **Confidence Penalty Caps**: Max -0.5 penalty ensures answers aren't completely destroyed by probe signals

5. **Full Transparency**: Every probe execution logged with prompt, response, and extracted signals

6. **Graceful Degradation**: If one probe fails, others continue

7. **No Truth Judgments**: Probes generate signals, not verdicts. System doesn't claim to know truth.

### Performance Characteristics

- **Baseline detection**: <100ms (deterministic regex)
- **Single probe**: 5-20 seconds (LLM call + parsing)
- **All probes parallel**: 15-20 seconds (limited by slowest probe)
- **Total analysis**: ~20 seconds (acceptable for quality gains)

### Future Enhancements

1. **Probe result caching**: Cache similar answers to reduce API calls
2. **Adaptive probe selection**: Choose probes based on answer type
3. **User-customizable penalties**: Let users adjust penalty weights
4. **Probe consensus scoring**: Weigh signals by multi-probe agreement
5. **Streaming analysis**: Start probes before master LLM finishes

---

## Document Metadata

**Created:** January 29, 2026  
**Author:** Real-AI System Documentation  
**System Version:** 0.1.0  
**Last Test Run:** January 29, 2026 (All probes passing)

---

**End of Document**
