"""
Test embeddings API endpoints.

This tests the embedding storage and search functionality.
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_store_conversation():
    """Test storing a conversation turn."""
    print("\n" + "="*80)
    print("TEST 1: Store Conversation Turn")
    print("="*80)
    
    url = f"{BASE_URL}/embeddings/store-conversation"
    payload = {
        "session_id": "test-session-001",
        "user_query": "What is machine learning?",
        "ai_response": "Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed.",
        "conversation_id": "test-conv-001"
    }
    
    print(f"\n📤 POST {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, json=payload)
        print(f"\n📥 Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 201
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_store_multiple_turns():
    """Store multiple conversation turns."""
    print("\n" + "="*80)
    print("TEST 2: Store Multiple Conversation Turns")
    print("="*80)
    
    url = f"{BASE_URL}/embeddings/store-conversation"
    
    conversations = [
        {
            "session_id": "test-session-001",
            "user_query": "Can you explain neural networks?",
            "ai_response": "Neural networks are computing systems inspired by biological neural networks. They consist of interconnected nodes (neurons) organized in layers.",
        },
        {
            "session_id": "test-session-001",
            "user_query": "What about deep learning?",
            "ai_response": "Deep learning is a subset of machine learning that uses neural networks with multiple layers (deep neural networks) to learn hierarchical representations.",
        }
    ]
    
    for i, conv in enumerate(conversations, 1):
        print(f"\n--- Turn {i+1} ---")
        response = requests.post(url, json=conv)
        print(f"Status: {response.status_code}")
        if response.status_code == 201:
            print(f"✅ Stored turn {i+1}")
        else:
            print(f"❌ Failed to store turn {i+1}")


def test_search_conversations():
    """Test semantic search over stored conversations."""
    print("\n" + "="*80)
    print("TEST 3: Search Relevant Conversations")
    print("="*80)
    
    url = f"{BASE_URL}/embeddings/search"
    payload = {
        "session_id": "test-session-001",
        "query": "Tell me about AI models with layers",
        "top_k": 3,
        "similarity_threshold": 0.5
    }
    
    print(f"\n📤 POST {url}")
    print(f"Search Query: {payload['query']}")
    
    try:
        response = requests.post(url, json=payload)
        print(f"\n📥 Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\nFound {data['total_results']} relevant conversations:")
            
            for turn in data['relevant_turns']:
                print(f"\n  Turn #{turn['turn_number']} (similarity: {turn['similarity']:.3f})")
                print(f"  {turn['content'][:150]}...")
        else:
            print(f"Response: {response.text}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_session_stats():
    """Test getting session statistics."""
    print("\n" + "="*80)
    print("TEST 4: Get Session Stats")
    print("="*80)
    
    url = f"{BASE_URL}/embeddings/session/test-session-001/stats"
    
    print(f"\n📤 GET {url}")
    
    try:
        response = requests.get(url)
        print(f"\n📥 Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("EMBEDDINGS API TEST SUITE")
    print("="*80)
    print("\n⚠️  Make sure:")
    print("  1. Backend is running (uvicorn app.main:app --reload)")
    print("  2. Database migration is complete")
    print("  3. Cloudflare credentials are configured")
    
    input("\nPress Enter to start tests...")
    
    # Run tests
    results = []
    
    results.append(("Store Single Conversation", test_store_conversation()))
    test_store_multiple_turns()  # Store more data
    results.append(("Search Conversations", test_search_conversations()))
    results.append(("Session Stats", test_session_stats()))
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status} - {test_name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    print(f"\nTotal: {passed_count}/{len(results)} tests passed")


if __name__ == "__main__":
    main()
