# Analysis API - Quick Reference

## 🚀 Starting the Server

```bash
# Make sure Docker PostgreSQL is running
docker ps

# Start FastAPI server
uvicorn app.main:app --reload

# Server will be at: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## 📋 Available Endpoints

### 1. Health Check
```
GET /analysis/health
```

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "available_models": 8,
  "timestamp": "2026-01-29T..."
}
```

---

### 2. Generate Text with Probe Analysis
```
POST /analysis/generate-with-probes
```

**Request Body:**
```json
{
  "prompt": "Explain how neural networks work",
  "model_id": "gemini-3-flash-preview",
  "run_probes": true,
  "domain": "tech",
  "temperature": 0.7,
  "max_tokens": 500
}
```

**Response:**
```json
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
      "multi_llm_penalty": -0.35,
      "final": 0.45
    },
    "total_signals": 8,
    "signals_by_type": {
      "ambiguous_claim": 2,
      "assumption": 3,
      "counterexample": 3
    },
    "probe_summaries": [...]
  },
  "request_id": "req-abc123",
  "timestamp": "2026-01-29T...",
  "success": true
}
```

---

### 3. Get Analysis Summary
```
GET /analysis/{request_id}/summary
```

**Response:**
```json
{
  "request_id": "req-abc123",
  "probes_executed": 3,
  "total_signals": 8,
  "confidence_impact": -0.35,
  "probe_summaries": [
    {"name": "claim_refinement", "signals": 2, "success": true},
    {"name": "assumption_detection", "signals": 3, "success": true},
    {"name": "counterexample_generation", "signals": 3, "success": true}
  ],
  "all_probes_successful": true
}
```

---

### 4. Get Detailed Probe Reports
```
GET /analysis/{request_id}/probe-reports
```

**Response:**
```json
{
  "request_id": "req-abc123",
  "total_probes": 3,
  "probe_reports": [
    {
      "probe_name": "claim_refinement",
      "model_used": "@cf/meta/llama-3-8b-instruct",
      "execution_time_ms": 8885,
      "signal_count": 2,
      "success": true,
      "prompt_sent": "You are analyzing...",
      "raw_response": "CLAIM: ...",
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
}
```

---

## 🧪 Testing

### Option 1: Swagger UI (Recommended)
1. Go to: http://localhost:8000/docs
2. Click on endpoint to test
3. Click "Try it out"
4. Fill in request body
5. Click "Execute"

### Option 2: Python Test Script
```bash
python test_api.py
```

### Option 3: cURL
```bash
# Health check
curl http://localhost:8000/analysis/health

# Generate with probes
curl -X POST http://localhost:8000/analysis/generate-with-probes \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain neural networks",
    "model_id": "gemini-3-flash-preview",
    "run_probes": true
  }'
```

---

## 📊 Available LLM Models

**Gemini (Google):**
- `gemini-3-flash-preview`
- `gemini-2.5-flash-lite`
- `gemini-1.5-flash`

**Cloudflare Workers AI:**
- `@cf/meta/llama-3.1-8b-instruct`
- `@cf/mistral/mistral-7b-instruct-v0.1`
- `@cf/microsoft/phi-2`
- And more...

---

## 🔍 What Happens During Analysis

1. **Master LLM generates answer** (2-4 seconds)
   - Uses your selected model (Gemini/Cloudflare)
   - Temperature and max_tokens applied

2. **Baseline detection runs** (<100ms)
   - Overconfidence detection (regex)
   - Memory grounding check
   - Claim extraction

3. **3 Probes run in parallel** (~15-20 seconds)
   - **Probe 1**: Claim Refinement (Llama-3-8b)
   - **Probe 2**: Assumption Detection (Mistral-7b)
   - **Probe 3**: Counterexample Generation (Llama-3-8b)

4. **Confidence score calculated**
   - Base: 0.5
   - Memory grounding: +0.3 or -0.2
   - Overconfidence: -0.2
   - Multi-LLM penalties: up to -0.5

5. **Everything saved to database**
   - Full probe logs in `probe_execution_logs`
   - Trust events in `trust_events`
   - Full transparency and auditability

---

## 🐛 Troubleshooting

### Error: "Cannot connect to database"
```bash
# Check Docker is running
docker ps

# Restart PostgreSQL
docker compose restart
```

### Error: "Model not found"
```bash
# Check available models
curl http://localhost:8000/llm/models
```

### Error: "Probes timeout"
- Cloudflare API might be slow
- Check your internet connection
- Try with `run_probes: false` first

---

## 📝 Next Steps

1. ✅ **Test in Swagger UI**: http://localhost:8000/docs
2. ✅ **Run test script**: `python test_api.py`
3. 🔜 **Build frontend** to consume these APIs
4. 🔜 **Deploy to Azure** with PostgreSQL

---

## 🎯 Key Features

✅ **Full transparency** - Every probe execution logged  
✅ **Parallel execution** - 3 probes run simultaneously  
✅ **System-owned confidence** - Deterministic scoring  
✅ **Database persistence** - All data stored in PostgreSQL  
✅ **RESTful API** - Standard HTTP endpoints  
✅ **Swagger docs** - Auto-generated API documentation
