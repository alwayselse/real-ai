# Frontend Integration API Documentation

## 🎯 Complete Backend API for Analytics Dashboard

All endpoints are tested and working. Base URL: `http://localhost:8000`

---

## 📋 Table View: Conversations List

### Endpoint
```http
GET /analytics/conversations
```

### Query Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | integer | 50 | Results per page (max: 500) |
| `offset` | integer | 0 | Pagination offset |
| `sort_by` | string | "created_at" | Sort field: created_at, confidence_score, total_signals, execution_time_ms |
| `sort_order` | string | "desc" | Sort order: asc or desc |
| `project_id` | string | null | Filter by project |
| `session_id` | string | null | Filter by session |
| `model_id` | string | null | Filter by model |
| `min_confidence` | float | null | Min confidence score (0-1) |
| `max_confidence` | float | null | Max confidence score (0-1) |
| `start_date` | datetime | null | Start date (ISO format) |
| `end_date` | datetime | null | End date (ISO format) |

### Response
```json
{
  "total": 156,
  "limit": 50,
  "offset": 0,
  "conversations": [
    {
      "id": 1,
      "request_id": "req-abc123",
      "timestamp": "2026-01-30T14:23:45Z",
      "model_id": "gemini-3-flash-preview",
      "provider": "gemini",
      "user_query": "Explain neural networks...",
      "ai_answer": "Neural networks are...",
      "confidence_score": 0.45,
      "total_signals": 8,
      "execution_time_ms": 3500,
      "probes_enabled": true,
      "overconfidence_detected": true,
      "memory_grounded": false,
      "session_id": "sess-001",
      "project_id": "proj-123"
    }
  ]
}
```

### Frontend Usage
```typescript
// Fetch conversations with filters and sorting
async function fetchConversations(page = 0, filters = {}) {
  const params = new URLSearchParams({
    limit: '20',
    offset: (page * 20).toString(),
    sort_by: filters.sortBy || 'created_at',
    sort_order: filters.sortOrder || 'desc',
    ...filters
  });
  
  const response = await fetch(`/analytics/conversations?${params}`);
  return response.json();
}

// Example: Filter by model and confidence
fetchConversations(0, {
  model_id: 'gemini-3-flash-preview',
  min_confidence: 0.5
});
```

---

## 🔍 Detail Modal: Full Conversation

### Endpoint
```http
GET /analytics/conversations/{request_id}
```

### Response
```json
{
  "conversation": {
    "id": 1,
    "request_id": "req-abc123",
    "timestamp": "2026-01-30T14:23:45Z",
    "model_id": "gemini-3-flash-preview",
    "provider": "gemini",
    "user_query": "Full query text here...",
    "ai_answer": "Full answer text here...",
    "confidence_score": 0.45,
    "total_signals": 8,
    "execution_time_ms": 3500,
    "probes_enabled": true,
    "domain": "tech",
    "temperature": 0.7,
    "max_tokens": 500,
    "ambiguous_claims": 2,
    "assumptions_detected": 3,
    "counterexamples_found": 3,
    "overconfidence_detected": true,
    "memory_grounded": false
  },
  "probe_logs": [
    {
      "id": 1,
      "probe_name": "claim_refinement",
      "model_used": "@cf/meta/llama-3-8b-instruct",
      "execution_time_ms": 8885,
      "signal_count": 2,
      "success": true,
      "reasoning_summary": "Detected 2 ambiguous claims"
    }
  ],
  "trust_events": []
}
```

### Frontend Usage
```typescript
async function fetchConversationDetail(requestId: string) {
  const response = await fetch(`/analytics/conversations/${requestId}`);
  return response.json();
}
```

---

## 📊 Charts: Analytics Data

### 1. Overview Statistics

**Endpoint:** `GET /analytics/stats/overview`

**Parameters:**
- `days` (default: 7, max: 365) - Date range
- `project_id` (optional) - Filter by project

**Response:**
```json
{
  "date_range_days": 7,
  "total_interactions": 156,
  "average_confidence": 0.523,
  "average_signals_per_interaction": 4.2,
  "average_execution_time_ms": 3200,
  "model_usage": {
    "gemini-3-flash-preview": 89,
    "llama-3.1-8b-instruct": 45
  },
  "detection_rates": {
    "overconfidence_rate": 0.342,
    "assumption_rate": 0.512,
    "counterexample_rate": 0.289,
    "memory_grounded_rate": 0.134
  },
  "probes_usage_rate": 0.876
}
```

**Use for:** Dashboard summary cards, pie charts

---

### 2. Model Comparison

**Endpoint:** `GET /analytics/stats/model-comparison`

**Parameters:**
- `days` (default: 30, max: 365)
- `project_id` (optional)

**Response:**
```json
{
  "date_range_days": 30,
  "models": [
    {
      "model_id": "gemini-3-flash-preview",
      "interaction_count": 89,
      "avg_confidence": 0.567,
      "avg_signals": 3.2,
      "avg_execution_time_ms": 3100,
      "overconfidence_rate": 0.234,
      "memory_grounded_rate": 0.156,
      "probes_usage_rate": 0.921
    }
  ]
}
```

**Use for:** Bar chart comparing models

**Chart Example:**
```typescript
// Recharts Bar Chart
<BarChart data={models}>
  <Bar dataKey="avg_confidence" fill="#8884d8" />
  <Bar dataKey="avg_signals" fill="#82ca9d" />
  <XAxis dataKey="model_id" />
  <YAxis />
</BarChart>
```

---

### 3. Confidence Trends (Time Series)

**Endpoint:** `GET /analytics/stats/trends`

**Parameters:**
- `days` (default: 30, max: 365)
- `project_id` (optional)

**Response:**
```json
{
  "date_range_days": 30,
  "trends": [
    {
      "date": "2026-01-01",
      "interaction_count": 12,
      "avg_confidence": 0.534,
      "avg_signals": 3.8
    },
    {
      "date": "2026-01-02",
      "interaction_count": 15,
      "avg_confidence": 0.567,
      "avg_signals": 3.2
    }
  ]
}
```

**Use for:** Line chart showing trends over time

**Chart Example:**
```typescript
// Recharts Line Chart
<LineChart data={trends}>
  <Line type="monotone" dataKey="avg_confidence" stroke="#8884d8" />
  <Line type="monotone" dataKey="avg_signals" stroke="#82ca9d" />
  <XAxis dataKey="date" />
  <YAxis />
</LineChart>
```

---

### 4. Signal Heatmap (NEW!)

**Endpoint:** `GET /analytics/stats/signal-heatmap`

**Parameters:**
- `days` (default: 30, max: 365)
- `project_id` (optional)

**Response:**
```json
{
  "date_range_days": 30,
  "heatmap": [
    {
      "model": "gemini-3-flash-preview",
      "ambiguous_claims": 45,
      "assumptions": 67,
      "counterexamples": 34,
      "overconfidence": 23,
      "total_interactions": 89,
      "avg_signals_per_interaction": 3.2
    }
  ]
}
```

**Use for:** Heatmap showing signal distribution by model

**Chart Example:**
```typescript
// Custom heatmap or table with color coding
const getHeatmapColor = (count, max) => {
  const intensity = count / max;
  return `rgba(255, 0, 0, ${intensity})`;
};

// Display as colored grid
<div className="heatmap">
  {heatmap.map(row => (
    <div key={row.model} className="heatmap-row">
      <div className="model-label">{row.model}</div>
      <div style={{backgroundColor: getHeatmapColor(row.ambiguous_claims, maxCount)}}>
        {row.ambiguous_claims}
      </div>
      <div style={{backgroundColor: getHeatmapColor(row.assumptions, maxCount)}}>
        {row.assumptions}
      </div>
    </div>
  ))}
</div>
```

---

### 5. Confidence Distribution (NEW!)

**Endpoint:** `GET /analytics/stats/confidence-distribution`

**Parameters:**
- `days` (default: 30, max: 365)
- `project_id` (optional)
- `bins` (default: 10, range: 5-50) - Number of histogram bins

**Response:**
```json
{
  "date_range_days": 30,
  "bins": [
    {
      "range": "0.00-0.10",
      "range_start": 0.0,
      "range_end": 0.1,
      "count": 5
    },
    {
      "range": "0.10-0.20",
      "range_start": 0.1,
      "range_end": 0.2,
      "count": 8
    }
  ],
  "total_conversations": 156
}
```

**Use for:** Histogram showing confidence score distribution

---

## 🔧 Filter Options Helper (NEW!)

**Endpoint:** `GET /analytics/filter-options`

**Response:**
```json
{
  "models": [
    "gemini-3-flash-preview",
    "gemini-2.5-flash-lite",
    "llama-3.1-8b-instruct"
  ],
  "providers": ["cloudflare", "gemini"],
  "projects": ["proj-123", "proj-456"],
  "domains": ["tech", "general", "science"]
}
```

**Use for:** Populate filter dropdowns dynamically

**Frontend Usage:**
```typescript
async function loadFilterOptions() {
  const options = await fetch('/analytics/filter-options').then(r => r.json());
  
  // Populate dropdowns
  setModelOptions(options.models);
  setProviderOptions(options.providers);
  setProjectOptions(options.projects);
  setDomainOptions(options.domains);
}
```

---

## 📥 Export: Download CSV

**Endpoint:** `GET /analytics/export/csv`

**Parameters:**
- `start_date` (optional) - Start date (ISO format)
- `end_date` (optional) - End date (ISO format)
- `project_id` (optional) - Filter by project
- `model_id` (optional) - Filter by model

**Response:** CSV file download

**CSV Columns:**
- request_id, timestamp, model_id, provider
- query, answer
- confidence_score, total_signals, execution_time_ms
- overconfidence, assumptions, counterexamples, ambiguous_claims
- memory_grounded, probes_enabled
- domain, temperature, max_tokens
- session_id, project_id

**Frontend Usage:**
```typescript
async function exportToCSV(filters = {}) {
  const params = new URLSearchParams(filters);
  const url = `/analytics/export/csv?${params}`;
  
  // Trigger download
  window.location.href = url;
  
  // Or fetch and process
  const response = await fetch(url);
  const blob = await response.blob();
  const downloadUrl = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = downloadUrl;
  a.download = 'conversations.csv';
  a.click();
}
```

---

## 🎨 Complete Dashboard Example

### React Component Structure

```typescript
// Dashboard.tsx
import { useState, useEffect } from 'react';

function AnalyticsDashboard() {
  const [overview, setOverview] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [trends, setTrends] = useState([]);
  const [heatmap, setHeatmap] = useState([]);
  const [filters, setFilters] = useState({});
  
  useEffect(() => {
    loadDashboardData();
  }, [filters]);
  
  async function loadDashboardData() {
    // Load all dashboard data
    const [overviewData, conversationsData, trendsData, heatmapData] = 
      await Promise.all([
        fetch('/analytics/stats/overview?days=7').then(r => r.json()),
        fetch('/analytics/conversations?limit=20').then(r => r.json()),
        fetch('/analytics/stats/trends?days=30').then(r => r.json()),
        fetch('/analytics/stats/signal-heatmap?days=30').then(r => r.json()),
      ]);
    
    setOverview(overviewData);
    setConversations(conversationsData.conversations);
    setTrends(trendsData.trends);
    setHeatmap(heatmapData.heatmap);
  }
  
  return (
    <div className="dashboard">
      {/* Summary Cards */}
      <div className="stats-grid">
        <StatCard 
          title="Total Interactions" 
          value={overview?.total_interactions} 
        />
        <StatCard 
          title="Avg Confidence" 
          value={overview?.average_confidence?.toFixed(3)} 
        />
        <StatCard 
          title="Avg Signals" 
          value={overview?.average_signals_per_interaction?.toFixed(1)} 
        />
      </div>
      
      {/* Charts */}
      <div className="charts-grid">
        <ConfidenceTrendChart data={trends} />
        <SignalHeatmap data={heatmap} />
        <ModelComparisonChart />
      </div>
      
      {/* Conversations Table */}
      <ConversationsTable 
        conversations={conversations}
        onRowClick={openDetailModal}
        filters={filters}
        onFilterChange={setFilters}
      />
      
      {/* Export Button */}
      <button onClick={exportToCSV}>
        Export to CSV
      </button>
    </div>
  );
}
```

---

## 🔐 Trust Metrics Dashboard (NEW!)

### 1. Overall Trust Metrics

**Endpoint:** `GET /trust/metrics`

**Parameters:**
- `window` (default: "30d") - Time window: "7d", "30d", "90d", "all"
- `model_id` (optional) - Filter by specific model
- `domain` (optional) - Filter by specific domain

**Response:**
```json
{
  "window": "30d",
  "start_date": "2025-12-30T00:00:00Z",
  "end_date": "2026-01-30T00:00:00Z",
  "total_conversations": 156,
  "total_trust_events": 45,
  "average_confidence": 0.523,
  "model_trust": {
    "total_events": 12,
    "positive_events": 8,
    "negative_events": 4,
    "trust_rate": 0.667
  },
  "domain_trust": null,
  "high_risk_outputs": 23,
  "contradictions_found": 5,
  "overclaims_found": 12,
  "total_signals": 487,
  "signals_by_type": {
    "ambiguous_claim": 145,
    "assumption": 212,
    "counterexample": 130
  }
}
```

**Use for:** Main trust dashboard summary

---

### 2. Model Trust Comparison

**Endpoint:** `GET /trust/models`

**Parameters:**
- `window` (default: "30d")

**Response:**
```json
[
  {
    "model_id": "gemini-3-flash-preview",
    "total_uses": 89,
    "average_confidence": 0.567,
    "total_signals": 287,
    "trust_rate": 0.567
  },
  {
    "model_id": "llama-3.1-8b-instruct",
    "total_uses": 45,
    "average_confidence": 0.489,
    "total_signals": 156,
    "trust_rate": 0.489
  }
]
```

**Use for:** Compare reliability across different models

---

### 3. Domain Trust Metrics

**Endpoint:** `GET /trust/domains`

**Parameters:**
- `window` (default: "30d")

**Response:**
```json
[
  {
    "domain": "tech",
    "total_uses": 67,
    "average_confidence": 0.612,
    "total_signals": 245,
    "trust_rate": 0.612
  },
  {
    "domain": "general",
    "total_uses": 45,
    "average_confidence": 0.498,
    "total_signals": 178,
    "trust_rate": 0.498
  }
]
```

**Use for:** See which domains produce most reliable outputs

---

### 4. Trust Trends Over Time

**Endpoint:** `GET /trust/trends`

**Parameters:**
- `window` (default: "30d")
- `model_id` (optional)
- `domain` (optional)

**Response:**
```json
{
  "window": "30d",
  "data_points": [
    {
      "date": "2026-01-01",
      "trust_rate": 0.534,
      "total_events": 12
    },
    {
      "date": "2026-01-02",
      "trust_rate": 0.567,
      "total_events": 15
    }
  ]
}
```

**Use for:** Line chart showing trust rate trends

---

## 🧠 Vector Embeddings & Semantic Search (NEW!)

### 1. Store Conversation with Embedding

**Endpoint:** `POST /embeddings/store-conversation`

**Request:**
```json
{
  "session_id": "sess-abc123",
  "user_query": "What is machine learning?",
  "ai_response": "Machine learning is a subset of AI...",
  "conversation_id": "req-xyz789"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Conversation turn stored with embedding",
  "embedding_id": 42,
  "session_id": "sess-abc123",
  "turn_number": 3,
  "embedding_model": "@cf/baai/bge-base-en-v1.5",
  "embedding_dimension": 768
}
```

**Use for:** Store each conversation turn for future semantic search

---

### 2. Semantic Search

**Endpoint:** `POST /embeddings/search`

**Request:**
```json
{
  "session_id": "sess-abc123",
  "query": "Tell me about ML",
  "top_k": 3,
  "similarity_threshold": 0.7
}
```

**Response:**
```json
{
  "session_id": "sess-abc123",
  "query": "Tell me about ML",
  "total_results": 2,
  "relevant_turns": [
    {
      "id": 42,
      "turn_number": 3,
      "content": "Q: What is machine learning?\nA: Machine learning is...",
      "conversation_id": "req-xyz789",
      "similarity": 0.89,
      "distance": 0.11
    },
    {
      "id": 38,
      "turn_number": 1,
      "content": "Q: Explain AI\nA: Artificial Intelligence...",
      "conversation_id": "req-abc456",
      "similarity": 0.75,
      "distance": 0.25
    }
  ]
}
```

**Use for:** Find relevant context from past conversations

**Frontend Usage:**
```typescript
// Store conversation after each turn
async function storeConversationTurn(sessionId: string, query: string, response: string) {
  await fetch('/embeddings/store-conversation', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      user_query: query,
      ai_response: response
    })
  });
}

// Search for relevant context
async function findRelevantContext(sessionId: string, query: string) {
  const response = await fetch('/embeddings/search', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      query: query,
      top_k: 3,
      similarity_threshold: 0.7
    })
  });
  return response.json();
}
```

---

### 3. Session Statistics

**Endpoint:** `GET /embeddings/session/{session_id}/stats`

**Response:**
```json
{
  "session_id": "sess-abc123",
  "total_turns": 5,
  "next_turn_number": 6
}
```

**Use for:** Track how many turns are stored in a session

---

## 🎓 Memory Learning System

### 1. List Pending Memory Candidates (NEW!)

**Endpoint:** `GET /memory-candidates/pending`

**Parameters:**
- `project_id` (optional) - Filter by project

**Response:**
```json
[
  {
    "id": 1,
    "project_id": 123,
    "memory_key": "python.asyncio.syntax",
    "memory_value": "Use 'async def' for coroutines",
    "evidence": "User correction showed proper async syntax",
    "scope": "project",
    "source_claim": "Old claim about async",
    "approved": false,
    "rejected": false,
    "created_at": "2026-01-30T10:00:00Z",
    "reviewed_at": "2026-01-30T10:00:00Z"
  }
]
```

**Use for:** Display memory candidates awaiting researcher review

**Frontend Usage:**
```typescript
// Fetch pending candidates
async function loadPendingCandidates(projectId?: number) {
  const params = projectId ? `?project_id=${projectId}` : '';
  const response = await fetch(`/memory-candidates/pending${params}`);
  return response.json();
}

// Review candidate
async function reviewCandidate(candidateId: number, approved: boolean) {
  await fetch(`/memory-candidates/${candidateId}/review`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ approved })
  });
}
```

---

### 2. User Corrections (Enhanced)

**Endpoint:** `POST /corrections`

**Request:**
```json
{
  "request_id": "req-abc123",
  "correction_type": "factual_error",
  "original_text": "Python 2 is still supported",
  "corrected_text": "Python 2 reached end-of-life in 2020",
  "explanation": "Python 2 is no longer maintained"
}
```

**Response:**
```json
{
  "id": 1,
  "request_id": "req-abc123",
  "correction_type": "factual_error",
  "original_text": "Python 2 is still supported",
  "corrected_text": "Python 2 reached end-of-life in 2020",
  "explanation": "Python 2 is no longer maintained",
  "created_at": "2026-01-30T10:00:00Z",
  "memory_candidate_created": true
}
```

**Key Feature:** Automatically creates a memory candidate that can be reviewed and approved!

---

## 💰 Cost Analytics & Forecasting (NEW!)

### 1. Cost Summary

**Endpoint:** `GET /cost/summary`

**Parameters:**
- `window` (default: "30d") - Time window: "7d", "30d", "90d", "all"
- `project_id` (optional) - Filter by project

**Response:**
```json
{
  "window": "30d",
  "start_date": "2025-12-30T00:00:00Z",
  "end_date": "2026-01-30T00:00:00Z",
  "total_cost_usd": 12.45,
  "total_requests": 1567,
  "total_tokens": 2847392,
  "avg_cost_per_request": 0.00794,
  "avg_tokens_per_request": 1816.3,
  "token_usage": {
    "total_tokens": 2847392,
    "input_tokens": 1245678,
    "output_tokens": 1601714,
    "requests_with_token_data": 1567,
    "total_requests": 1567
  },
  "by_model": [
    {
      "identifier": "gemini-3-flash-preview",
      "total_cost_usd": 8.93,
      "request_count": 1234,
      "total_tokens": 2234567,
      "avg_cost_per_request": 0.00724
    },
    {
      "identifier": "@cf/meta/llama-3.1-8b-instruct",
      "total_cost_usd": 3.52,
      "request_count": 333,
      "total_tokens": 612825,
      "avg_cost_per_request": 0.01057
    }
  ],
  "by_provider": [
    {
      "identifier": "gemini",
      "total_cost_usd": 8.93,
      "request_count": 1234,
      "total_tokens": 2234567,
      "avg_cost_per_request": 0.00724
    },
    {
      "identifier": "cloudflare",
      "total_cost_usd": 3.52,
      "request_count": 333,
      "total_tokens": 612825,
      "avg_cost_per_request": 0.01057
    }
  ]
}
```

**Use for:** Main cost dashboard showing total spend and breakdowns

**Frontend Usage:**
```typescript
async function loadCostSummary(window = '30d') {
  const response = await fetch(`/cost/summary?window=${window}`);
  const data = await response.json();
  
  // Display in dashboard
  displayTotalCost(data.total_cost_usd);
  renderCostByModelChart(data.by_model);
  renderTokenUsageStats(data.token_usage);
}
```

---

### 2. Cost Trends

**Endpoint:** `GET /cost/trends`

**Parameters:**
- `window` (default: "30d")
- `project_id` (optional)

**Response:**
```json
{
  "window": "30d",
  "daily_costs": [
    {
      "date": "2026-01-01",
      "cost_usd": 0.45,
      "requests": 67,
      "tokens": 98234
    },
    {
      "date": "2026-01-02",
      "cost_usd": 0.52,
      "requests": 78,
      "tokens": 112456
    }
  ]
}
```

**Use for:** Line chart showing daily cost trends

**Chart Example:**
```typescript
import { LineChart, Line, XAxis, YAxis, Tooltip } from 'recharts';

<LineChart data={dailyCosts}>
  <Line type="monotone" dataKey="cost_usd" stroke="#10b981" name="Cost ($)" />
  <Line type="monotone" dataKey="requests" stroke="#3b82f6" name="Requests" />
  <XAxis dataKey="date" />
  <YAxis yAxisId="left" />
  <YAxis yAxisId="right" orientation="right" />
  <Tooltip />
</LineChart>
```

---

### 3. Cost Forecast (AI-Powered)

**Endpoint:** `GET /cost/forecast`

**Parameters:**
- `forecast_days` (default: 30) - Days to forecast
- `historical_days` (default: 30) - Historical data to analyze
- `project_id` (optional)

**Response:**
```json
{
  "forecast_days": 30,
  "historical_days": 30,
  "historical_data": [
    {
      "date": "2026-01-01",
      "forecasted_cost_usd": 0.45,
      "confidence_interval_low": 0.36,
      "confidence_interval_high": 0.54,
      "is_historical": true
    }
  ],
  "forecast": [
    {
      "date": "2026-01-31",
      "forecasted_cost_usd": 0.58,
      "confidence_interval_low": 0.41,
      "confidence_interval_high": 0.75,
      "is_historical": false
    }
  ],
  "predicted_monthly_cost": 17.40,
  "predicted_annual_cost": 211.70,
  "trend": "increasing",
  "avg_daily_cost": 0.58,
  "growth_rate_percent": 15.3
}
```

**Use for:** Forecasting future costs with confidence intervals

**Key Features:**
- **Linear regression** on historical daily costs
- **Confidence intervals** for uncertainty visualization
- **Trend detection** (increasing, decreasing, stable)
- **Monthly/annual projections** for budgeting

**Frontend Usage:**
```typescript
async function loadCostForecast() {
  const response = await fetch('/cost/forecast?forecast_days=30&historical_days=30');
  const data = await response.json();
  
  // Show predictions
  displayPrediction('Monthly', data.predicted_monthly_cost);
  displayPrediction('Annual', data.predicted_annual_cost);
  
  // Show trend
  displayTrendBadge(data.trend, data.growth_rate_percent);
  
  // Render forecast chart with confidence intervals
  renderForecastChart(data.historical_data, data.forecast);
}
```

**Chart Example with Confidence Bands:**
```typescript
import { LineChart, Line, Area, XAxis, YAxis } from 'recharts';

// Combine historical + forecast
const chartData = [...historical_data, ...forecast];

<LineChart data={chartData}>
  {/* Confidence interval band */}
  <Area 
    type="monotone" 
    dataKey="confidence_interval_high" 
    fill="#10b981" 
    fillOpacity={0.2}
    stroke="none"
  />
  <Area 
    type="monotone" 
    dataKey="confidence_interval_low" 
    fill="#10b981" 
    fillOpacity={0.2}
    stroke="none"
  />
  
  {/* Main forecast line */}
  <Line 
    type="monotone" 
    dataKey="forecasted_cost_usd" 
    stroke="#10b981" 
    strokeWidth={2}
    dot={(props) => props.payload.is_historical ? null : { fill: '#10b981' }}
  />
  
  <XAxis dataKey="date" />
  <YAxis />
</LineChart>
```

---

### 4. Model Pricing

**Endpoint:** `GET /cost/pricing`

**Response:**
```json
[
  {
    "model_id": "gemini-3-flash-preview",
    "provider": "gemini",
    "pricing_type": "per_token",
    "input_per_1m": 0.075,
    "output_per_1m": 0.30,
    "per_request": null
  },
  {
    "model_id": "@cf/meta/llama-3.1-8b-instruct",
    "provider": "cloudflare",
    "pricing_type": "per_request",
    "input_per_1m": null,
    "output_per_1m": null,
    "per_request": 0.000011
  }
]
```

**Use for:** Display pricing info, calculate estimates before requests

**Frontend Usage:**
```typescript
async function estimateCost(modelId: string, estimatedTokens: number) {
  const pricingList = await fetch('/cost/pricing').then(r => r.json());
  const pricing = pricingList.find(p => p.model_id === modelId);
  
  if (pricing.pricing_type === 'per_request') {
    return pricing.per_request;
  } else {
    // Token-based pricing
    const inputCost = (estimatedTokens * 0.5 / 1_000_000) * pricing.input_per_1m;
    const outputCost = (estimatedTokens * 0.5 / 1_000_000) * pricing.output_per_1m;
    return inputCost + outputCost;
  }
}
```

---

### Cost Dashboard Example

```typescript
function CostDashboard() {
  const [summary, setSummary] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [trends, setTrends] = useState(null);
  
  useEffect(() => {
    loadCostData();
  }, []);
  
  async function loadCostData() {
    const [summaryData, forecastData, trendsData] = await Promise.all([
      fetch('/cost/summary?window=30d').then(r => r.json()),
      fetch('/cost/forecast?forecast_days=30').then(r => r.json()),
      fetch('/cost/trends?window=30d').then(r => r.json())
    ]);
    
    setSummary(summaryData);
    setForecast(forecastData);
    setTrends(trendsData);
  }
  
  return (
    <div className="cost-dashboard">
      {/* Summary Cards */}
      <div className="cost-summary">
        <Card title="Total Cost (30d)">
          ${summary?.total_cost_usd.toFixed(2)}
        </Card>
        <Card title="Predicted Monthly">
          ${forecast?.predicted_monthly_cost.toFixed(2)}
          <Badge color={getTrendColor(forecast?.trend)}>
            {forecast?.trend} {forecast?.growth_rate_percent}%
          </Badge>
        </Card>
        <Card title="Avg Cost/Request">
          ${summary?.avg_cost_per_request.toFixed(4)}
        </Card>
        <Card title="Total Tokens">
          {(summary?.total_tokens / 1_000_000).toFixed(2)}M
        </Card>
      </div>
      
      {/* Charts */}
      <div className="charts-grid">
        <CostTrendsChart data={trends?.daily_costs} />
        <CostForecastChart 
          historical={forecast?.historical_data}
          forecast={forecast?.forecast}
        />
        <CostByModelChart data={summary?.by_model} />
        <TokenUsageChart data={summary?.token_usage} />
      </div>
      
      {/* Breakdown Tables */}
      <CostBreakdownTable 
        byModel={summary?.by_model}
        byProvider={summary?.by_provider}
      />
    </div>
  );
}
```

---

## ✅ Backend Status (v1.3.1)

**All endpoints implemented and tested:**

**Analytics (v1.1):**
- ✅ Conversations list with filters, sorting, pagination
- ✅ Conversation detail with probe logs
- ✅ Overview statistics
- ✅ Model comparison
- ✅ Time-series trends
- ✅ Signal heatmap
- ✅ Confidence distribution
- ✅ Filter options helper
- ✅ CSV export

**Vector Embeddings (v1.2):**
- ✅ Store conversation turns with embeddings (Cloudflare Workers AI)
- ✅ Semantic search using pgvector cosine similarity
- ✅ Session statistics

**Trust Metrics (v1.3):**
- ✅ Overall trust dashboard metrics
- ✅ Model trust comparison
- ✅ Domain trust analysis
- ✅ Trust trends over time

**Cost Analytics (v1.4):**
- ✅ Token usage tracking (input/output/total)
- ✅ Cost calculation and storage
- ✅ Cost summary with breakdowns by model/provider
- ✅ Daily cost trends
- ✅ AI-powered cost forecasting with confidence intervals
- ✅ Model pricing information API

**Learning System (v1.3):**
- ✅ List pending memory candidates
- ✅ Auto-create memory candidates from user corrections
- ✅ Memory candidate review workflow

**Hallucination Detection (v1.3 - Integrated):**
- ✅ Memory contradictions detection in analysis pipeline
- ✅ Overclaims detection in analysis pipeline
- ✅ Session context auto-injection from embeddings
- ✅ Automatic embedding storage after generation

**No breaking changes - all existing functionality preserved!**

---

## 🚀 Ready for Frontend Implementation

The backend is 100% ready. You can now:

1. **Build the analytics dashboard** - Use `/analytics/*` endpoints
2. **Create trust monitoring** - Use `/trust/*` endpoints
3. **Implement semantic search** - Use `/embeddings/*` endpoints
4. **Build memory review UI** - Use `/memory-candidates/pending` endpoint
5. **Connect corrections to learning** - User corrections auto-create memory candidates
6. **Track costs and forecast budget** - Use `/cost/*` endpoints for usage analytics and predictions

**Deployment:** Live at https://real-ai-backend.azurewebsites.net

All data structures are optimized for frontend consumption. No additional backend work needed!
