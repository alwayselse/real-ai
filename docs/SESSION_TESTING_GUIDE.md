# Session Memory Testing Guide

## Quick Start

### 1. Backend Setup
```bash
cd backend
# Migration already run ✅
# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend Build
```bash
cd frontend
npm run build
cd ..
cd backend
Remove-Item -Recurse -Force static
Copy-Item -Recurse ../frontend/dist static
```

### 3. Test Session Creation
```bash
# Create a new session
curl -X POST http://localhost:8000/sessions/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Session"}'

# List all sessions
curl http://localhost:8000/sessions/
```

## Manual Testing Checklist

### Session Creation
- [ ] Open http://localhost:8000
- [ ] Click hamburger menu (top-left)
- [ ] Session sidebar appears
- [ ] Click "New Chat" button
- [ ] New session created
- [ ] Sidebar shows "New Conversation"

### Message Sending
- [ ] Type a message: "Hello, what is 2+2?"
- [ ] Send message
- [ ] AI responds
- [ ] Session title auto-updates to "Hello, what is 2+2?..."
- [ ] Message count shows "1 messages"

### Session Persistence
- [ ] Send 2-3 more messages
- [ ] Refresh the page (F5)
- [ ] Session loads automatically
- [ ] All messages restored
- [ ] Can continue conversation

### Session Switching
- [ ] Click "New Chat" to create second session
- [ ] Send message in new session
- [ ] Click hamburger menu
- [ ] See both sessions listed
- [ ] Click first session
- [ ] First session messages load
- [ ] Click second session
- [ ] Second session messages load

### Session Rename
- [ ] Hover over a session in sidebar
- [ ] Edit icon appears
- [ ] Click edit icon
- [ ] Input field appears
- [ ] Type new name
- [ ] Press Enter or click away
- [ ] Session renamed

### Session Delete
- [ ] Hover over a session
- [ ] Delete icon appears (red)
- [ ] Click delete
- [ ] Confirmation dialog appears
- [ ] Confirm deletion
- [ ] Session removed from sidebar

### Mobile Responsiveness
- [ ] Resize browser to mobile width
- [ ] Sidebar hidden by default
- [ ] Click hamburger menu
- [ ] Sidebar slides in from left
- [ ] Black overlay appears
- [ ] Click overlay
- [ ] Sidebar closes

## API Testing (Postman/curl)

### Create Session
```bash
curl -X POST http://localhost:8000/sessions/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "API Test Session",
    "context_strategy": "rolling",
    "max_context_messages": 10
  }'
```

Expected: 200 OK with session JSON

### List Sessions
```bash
curl http://localhost:8000/sessions/?limit=50
```

Expected: Array of sessions ordered by updated_at DESC

### Get Session with Messages
```bash
# Replace {session_id} with actual ID
curl http://localhost:8000/sessions/{session_id}
```

Expected: Session object + messages array

### Update Session
```bash
curl -X PATCH http://localhost:8000/sessions/{session_id} \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'
```

Expected: 200 OK with updated session

### Archive Session
```bash
curl -X POST http://localhost:8000/sessions/{session_id}/archive
```

Expected: 200 OK, session hidden from default listing

### Delete Session
```bash
curl -X DELETE http://localhost:8000/sessions/{session_id}
```

Expected: 200 OK, session and messages permanently deleted

### Get Session Stats
```bash
curl http://localhost:8000/sessions/{session_id}/stats
```

Expected: Session statistics including avg_confidence

## Database Verification

### Check Tables
```sql
-- View chat_sessions table
SELECT * FROM chat_sessions ORDER BY updated_at DESC LIMIT 10;

-- View conversation_logs with turn_number
SELECT session_id, turn_number, user_query, created_at 
FROM conversation_logs 
WHERE session_id = 'your_session_id'
ORDER BY turn_number;

-- Check indexes
SELECT indexname, indexdef 
FROM pg_indexes 
WHERE tablename IN ('chat_sessions', 'conversation_logs');
```

## Error Scenarios

### Session Not Found
```bash
curl http://localhost:8000/sessions/nonexistent-id
```

Expected: 404 Not Found

### Invalid Session Data
```bash
curl -X POST http://localhost:8000/sessions/ \
  -H "Content-Type: application/json" \
  -d '{"invalid": "data"}'
```

Expected: 422 Validation Error

### Empty Session List
- Delete all sessions
- List sessions
- Expected: Empty array `[]`

## Performance Testing

### Create 100 Sessions
```python
import requests

for i in range(100):
    requests.post('http://localhost:8000/sessions/', json={
        'title': f'Test Session {i}'
    })
```

### List Sessions Performance
```bash
time curl http://localhost:8000/sessions/?limit=100
```

Expected: < 500ms response time

### Load Session with 50 Messages
```python
# Send 50 messages to one session
session_id = "your_session_id"
for i in range(50):
    requests.post('http://localhost:8000/analysis/generate-with-probes', json={
        'prompt': f'Test message {i}',
        'model_id': '@cf/meta/llama-3.3-70b-instruct-fp8-fast',
        'session_id': session_id,
        'run_probes': False
    })

# Load session
time curl http://localhost:8000/sessions/{session_id}
```

Expected: < 1000ms response time

## Context Management Testing

### Rolling Window
```python
# Send 20 messages to create long conversation
session_id = "test_session"

for i in range(20):
    requests.post('http://localhost:8000/analysis/generate-with-probes', json={
        'prompt': f'Message {i}: Tell me about machine learning',
        'model_id': '@cf/meta/llama-3.3-70b-instruct-fp8-fast',
        'session_id': session_id,
        'run_probes': False
    })

# Get context (should return only last 10 messages)
response = requests.get(f'http://localhost:8000/sessions/{session_id}/context?max_messages=10')
print(f"Context has {response.json()['message_count']} messages")
```

Expected: message_count = 10

### Adaptive Context
```python
# Create very long message
long_prompt = "What is AI? " * 1000  # ~10k tokens

requests.post('http://localhost:8000/analysis/generate-with-probes', json={
    'prompt': long_prompt,
    'model_id': '@cf/meta/llama-3.3-70b-instruct-fp8-fast',
    'session_id': 'long_session',
    'run_probes': False
})

# Get adaptive context
response = requests.get('http://localhost:8000/sessions/long_session/context')
print(response.json())
```

Expected: Context adjusted to fit token budget

## Integration Testing

### Temporary Chat Mode
- [ ] Enable temporary chat mode
- [ ] Send messages
- [ ] Verify no session created
- [ ] Verify no entries in conversation_logs

### Session + Hallucination Detection
- [ ] Create new session
- [ ] Send: "Python was invented in 1950"
- [ ] Verify confidence score calculated
- [ ] Verify turn_number stored
- [ ] Check session stats for avg_confidence

### Session + Memory Grounding
- [ ] Create session
- [ ] Add user memory: "I work at OpenAI"
- [ ] Send: "Where do I work?"
- [ ] Verify memory_grounded = true
- [ ] Check session has memory context

## Troubleshooting

### Sessions not persisting
- Check database connection
- Verify chat_sessions table exists
- Check browser localStorage for last_session_id

### Messages out of order
- Verify turn_number incrementing correctly
- Check ORDER BY turn_number in queries

### Context not loading
- Check session_id matches in conversation_logs
- Verify SessionManager.get_session_messages()

### Frontend not showing sessions
- Check API response: /sessions/
- Verify SessionContext provider wrapping App
- Check browser console for errors

### Title not auto-generating
- Send message with run_probes: false (faster)
- Check message_count = 1
- Verify auto_generate_title() called

## Success Criteria

✅ **All features working**
- Sessions persist across refreshes
- Messages load in correct order
- Context management prevents overflow
- Auto-title generation works
- Session CRUD operations work
- Mobile-responsive sidebar
- No breaking changes to existing features

✅ **Performance acceptable**
- Session listing < 500ms
- Message loading < 1000ms
- No database connection leaks

✅ **Error handling robust**
- 404 for missing sessions
- 422 for validation errors
- Graceful fallbacks

## Deployment Checklist

Before deploying to Azure:

- [ ] All tests passing
- [ ] No console errors in browser
- [ ] Database migration run on production
- [ ] Frontend built and copied to backend/static
- [ ] Environment variables set (DATABASE_URL)
- [ ] Health check passes: /health
- [ ] Sessions API accessible: /sessions/
- [ ] Backup database before deploy
- [ ] Update version number
- [ ] Create git tag: v1.11-session-memory
