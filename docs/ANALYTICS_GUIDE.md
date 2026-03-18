# Analytics System - Quick Reference

## 📊 Overview

The Analytics System provides comprehensive logging and analysis of all AI interactions for researchers and developers. Every conversation is logged with detailed metadata, performance metrics, and hallucination detection results.

---

## 🗄️ What Gets Logged

Each conversation captures:
- **User Input**: Query text, domain, parameters
- **Model Info**: Model ID, provider, temperature, max_tokens
- **AI Response**: Answer text, execution time
- **Analysis Results**: Confidence score, signal counts, detection flags
- **Context**: Session ID, project ID, timestamps

---

## 🚀 Available Endpoints

### 1. List Conversations
```http
GET /analytics/conversations?limit=50&offset=0
```

**Query Parameters:**
- `limit` (default: 50, max: 500) - Results per page
- `offset` (default: 0) - Pagination offset
- `project_id` - Filter by project
- `session_id` - Filter by session
- `model_id` - Filter by specific model
- `min_confidence` / `max_confidence` - Confidence range
- `start_date` / `end_date` - Date range (ISO format)

**Response:**
```json
{
  "total": 1234,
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
      "memory_grounded": false
    }
  ]
}
```

---

### 2. Get Conversation Detail
```http
GET /analytics/conversations/{request_id}
```

**Response includes:**
- Full conversation details (no truncation)
- Associated probe execution logs
- Related trust events

---

### 3. Analytics Overview
```http
GET /analytics/stats/overview?days=7&project_id=123
```

**Returns:**
- Total interactions
- Average confidence score
- Average signals per interaction
- Average execution time
- Model usage breakdown
- Detection rates (overconfidence, assumptions, etc.)
- Probes usage rate

**Example Response:**
```json
{
  "date_range_days": 7,
  "total_interactions": 156,
  "average_confidence": 0.523,
  "average_signals_per_interaction": 4.2,
  "average_execution_time_ms": 3200,
  "model_usage": {
    "gemini-3-flash-preview": 89,
    "llama-3.1-8b-instruct": 45,
    "mistral-7b-instruct": 22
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

---

### 4. Model Comparison
```http
GET /analytics/stats/model-comparison?days=30
```

**Returns:** Performance comparison across all models
- Interaction count per model
- Average confidence
- Average signals
- Average execution time
- Detection rates

---

### 5. Trends
```http
GET /analytics/stats/trends?days=30
```

**Returns:** Daily aggregates for time-series charting
- Interaction count per day
- Average confidence per day
- Average signals per day

---

### 6. Export to CSV
```http
GET /analytics/export/csv?start_date=2026-01-01&end_date=2026-01-31&project_id=123
```

**Downloads CSV file with all conversation data**

CSV Columns:
- request_id, timestamp, model_id, provider
- query, answer
- confidence_score, total_signals, execution_time_ms
- overconfidence, assumptions, counterexamples, ambiguous_claims
- memory_grounded, probes_enabled
- domain, temperature, max_tokens
- session_id, project_id

---

## 📈 Frontend Integration Examples

### React Component - Conversation Table

```typescript
import { useState, useEffect } from 'react';

interface Conversation {
  request_id: string;
  timestamp: string;
  model_id: string;
  confidence_score: number;
  total_signals: number;
  execution_time_ms: number;
  user_query: string;
}

function ConversationTable() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(0);
  const [total, setTotal] = useState(0);
  
  useEffect(() => {
    fetchConversations();
  }, [page]);
  
  async function fetchConversations() {
    setLoading(true);
    const response = await fetch(
      `/analytics/conversations?limit=20&offset=${page * 20}`
    );
    const data = await response.json();
    setConversations(data.conversations);
    setTotal(data.total);
    setLoading(false);
  }
  
  return (
    <div>
      <h2>AI Conversations Log</h2>
      <table>
        <thead>
          <tr>
            <th>Timestamp</th>
            <th>Model</th>
            <th>Query</th>
            <th>Confidence</th>
            <th>Signals</th>
            <th>Time</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {conversations.map((conv) => (
            <tr key={conv.request_id}>
              <td>{new Date(conv.timestamp).toLocaleString()}</td>
              <td>{conv.model_id}</td>
              <td>{conv.user_query.substring(0, 50)}...</td>
              <td>
                <ConfidenceBadge score={conv.confidence_score} />
              </td>
              <td>{conv.total_signals}</td>
              <td>{conv.execution_time_ms}ms</td>
              <td>
                <button onClick={() => viewDetail(conv.request_id)}>
                  View
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      
      <Pagination 
        page={page} 
        total={total} 
        onPageChange={setPage} 
      />
    </div>
  );
}
```

### Dashboard Statistics

```typescript
import { useEffect, useState } from 'react';

function AnalyticsDashboard() {
  const [stats, setStats] = useState(null);
  
  useEffect(() => {
    fetch('/analytics/stats/overview?days=7')
      .then(res => res.json())
      .then(setStats);
  }, []);
  
  if (!stats) return <div>Loading...</div>;
  
  return (
    <div className="dashboard">
      <StatCard 
        title="Total Interactions"
        value={stats.total_interactions}
      />
      <StatCard 
        title="Avg Confidence"
        value={stats.average_confidence?.toFixed(3)}
      />
      <StatCard 
        title="Avg Signals"
        value={stats.average_signals_per_interaction?.toFixed(1)}
      />
      
      <ModelUsageChart data={stats.model_usage} />
      <DetectionRatesChart data={stats.detection_rates} />
    </div>
  );
}
```

---

## 🔍 Use Cases

### For Researchers
1. **Model Performance Analysis**: Compare which models produce higher confidence
2. **Pattern Detection**: Identify domains or query types that trigger more signals
3. **Time Series Analysis**: Track confidence trends over time
4. **Export for Papers**: Download CSV for statistical analysis in R/Python

### For Developers
1. **Debugging**: Trace specific interactions and see full probe logs
2. **Optimization**: Identify slow queries or models
3. **Quality Assurance**: Monitor detection rates and confidence scores
4. **A/B Testing**: Compare different model configurations

---

## 🎯 Key Insights You Can Extract

1. **Confidence Trends**: Is overall confidence improving over time?
2. **Model Reliability**: Which models consistently score higher?
3. **Query Complexity**: Do longer queries have lower confidence?
4. **Probe Impact**: How much do probes improve detection?
5. **Domain Performance**: Which domains need more memory/training?
6. **Peak Usage Times**: When is the system most active?
7. **Error Patterns**: What types of signals appear most often?

---

## 🧪 Testing

Run the test suite:
```bash
cd backend
python test_analytics.py
```

Or test manually via Swagger UI:
```
http://localhost:8000/docs
```

Navigate to the "Analytics" section.

---

## 📝 Database Schema

The `conversation_logs` table structure:

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| request_id | STRING | Unique request identifier (indexed) |
| user_id | STRING | Optional user identifier |
| session_id | STRING | Session identifier |
| project_id | STRING | Project identifier |
| model_id | STRING | LLM model used |
| provider | STRING | Provider (gemini, cloudflare) |
| user_query | TEXT | User's input query |
| domain | STRING | Query domain/category |
| ai_answer | TEXT | LLM's response |
| execution_time_ms | INTEGER | Response time |
| probes_enabled | STRING | "true" or "false" |
| confidence_score | FLOAT | 0.0 - 1.0 |
| total_signals | INTEGER | Total hallucination signals |
| ambiguous_claims | INTEGER | Count of ambiguous claims |
| assumptions_detected | INTEGER | Count of assumptions |
| counterexamples_found | INTEGER | Count of counterexamples |
| overconfidence_detected | STRING | "true" or "false" |
| memory_grounded | STRING | "true" or "false" |
| temperature | FLOAT | Model temperature |
| max_tokens | INTEGER | Max token limit |
| user_corrected | STRING | User submitted correction |
| user_rating | INTEGER | 1-5 star rating (optional) |
| created_at | DATETIME | Timestamp (indexed) |

---

## 🎨 Recommended Visualizations

1. **Line Chart**: Confidence score over time
2. **Bar Chart**: Model comparison (avg confidence)
3. **Pie Chart**: Model usage distribution
4. **Heatmap**: Signals by model and domain
5. **Scatter Plot**: Query length vs confidence
6. **Area Chart**: Daily interaction volume
7. **Gauge**: Current average confidence
8. **Table**: Recent conversations (paginated)

---

## ⚡ Performance Notes

- Indexes on: `request_id`, `created_at`, `model_id`, `session_id`, `project_id`
- CSV export streams data (doesn't load all into memory)
- Pagination required for large datasets
- Consider archiving old logs for performance

---

## 🔐 Future Enhancements

- [ ] User authentication and per-user analytics
- [ ] Real-time analytics with WebSocket
- [ ] Anomaly detection (sudden confidence drops)
- [ ] Automated reports (weekly email summaries)
- [ ] Advanced filtering (regex on queries)
- [ ] Comparison views (before/after changes)
- [ ] Cost tracking (token usage per model)
