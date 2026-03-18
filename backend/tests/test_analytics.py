"""
Test script for Analytics API

Tests all analytics endpoints to verify the implementation.
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"

def test_health():
    """Test basic health endpoint"""
    print("\n🔍 Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/analysis/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200


def test_generate_with_probes():
    """Test generation with probes (creates conversation log)"""
    print("\n🔍 Testing generation with probes (creates conversation log)...")
    
    payload = {
        "prompt": "Explain how machine learning works in simple terms",
        "model_id": "gemini-3-flash-preview",
        "run_probes": True,
        "domain": "tech",
        "temperature": 0.7,
        "max_tokens": 300,
        "session_id": "test-session-001",
        "project_id": 123
    }
    
    response = requests.post(
        f"{BASE_URL}/analysis/generate-with-probes",
        json=payload
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Request ID: {result.get('request_id')}")
        print(f"Model: {result.get('model')}")
        print(f"Answer length: {len(result.get('answer', ''))}")
        if result.get('analysis'):
            print(f"Confidence: {result['analysis'].get('confidence_score')}")
            print(f"Total signals: {result['analysis'].get('total_signals')}")
        return result.get('request_id')
    else:
        print(f"Error: {response.text}")
        return None


def test_list_conversations():
    """Test listing conversations"""
    print("\n🔍 Testing list conversations...")
    
    response = requests.get(f"{BASE_URL}/analytics/conversations?limit=10")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Total conversations: {result.get('total')}")
        print(f"Returned: {len(result.get('conversations', []))}")
        
        if result['conversations']:
            conv = result['conversations'][0]
            print(f"\nFirst conversation:")
            print(f"  Request ID: {conv.get('request_id')}")
            print(f"  Model: {conv.get('model_id')}")
            print(f"  Confidence: {conv.get('confidence_score')}")
            print(f"  Signals: {conv.get('total_signals')}")
    else:
        print(f"Error: {response.text}")


def test_conversation_detail(request_id):
    """Test getting conversation detail"""
    if not request_id:
        print("\n⚠️ Skipping conversation detail test (no request_id)")
        return
    
    print(f"\n🔍 Testing conversation detail for {request_id}...")
    
    response = requests.get(f"{BASE_URL}/analytics/conversations/{request_id}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Conversation found!")
        print(f"  Model: {result['conversation'].get('model_id')}")
        print(f"  Query length: {len(result['conversation'].get('user_query', ''))}")
        print(f"  Answer length: {len(result['conversation'].get('ai_answer', ''))}")
        print(f"  Probe logs: {len(result.get('probe_logs', []))}")
        print(f"  Trust events: {len(result.get('trust_events', []))}")
    else:
        print(f"Error: {response.text}")


def test_analytics_overview():
    """Test analytics overview"""
    print("\n🔍 Testing analytics overview...")
    
    response = requests.get(f"{BASE_URL}/analytics/stats/overview?days=7")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Total interactions (7 days): {result.get('total_interactions')}")
        print(f"Average confidence: {result.get('average_confidence')}")
        print(f"Average signals: {result.get('average_signals_per_interaction')}")
        print(f"Model usage: {result.get('model_usage')}")
        print(f"Detection rates: {result.get('detection_rates')}")
    else:
        print(f"Error: {response.text}")


def test_model_comparison():
    """Test model comparison"""
    print("\n🔍 Testing model comparison...")
    
    response = requests.get(f"{BASE_URL}/analytics/stats/model-comparison?days=30")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Models compared: {len(result.get('models', []))}")
        
        for model in result.get('models', [])[:3]:
            print(f"\n  {model['model_id']}:")
            print(f"    Interactions: {model['interaction_count']}")
            print(f"    Avg confidence: {model['avg_confidence']}")
            print(f"    Avg signals: {model['avg_signals']}")
    else:
        print(f"Error: {response.text}")


def test_trends():
    """Test trends endpoint"""
    print("\n🔍 Testing trends...")
    
    response = requests.get(f"{BASE_URL}/analytics/stats/trends?days=7")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Trend data points: {len(result.get('trends', []))}")
        
        if result.get('trends'):
            print(f"\nLatest trend:")
            latest = result['trends'][-1]
            print(f"  Date: {latest['date']}")
            print(f"  Interactions: {latest['interaction_count']}")
            print(f"  Avg confidence: {latest['avg_confidence']}")
    else:
        print(f"Error: {response.text}")


def test_export_csv():
    """Test CSV export"""
    print("\n🔍 Testing CSV export...")
    
    response = requests.get(f"{BASE_URL}/analytics/export/csv")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        print(f"CSV size: {len(response.content)} bytes")
        print(f"First 200 chars: {response.text[:200]}")
    else:
        print(f"Error: {response.text}")


def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 Analytics API Test Suite")
    print("=" * 60)
    
    # First check if server is up
    if not test_health():
        print("\n❌ Server not responding. Make sure it's running:")
        print("   uvicorn app.main:app --reload")
        return
    
    # Create a conversation log
    request_id = test_generate_with_probes()
    
    # Test analytics endpoints
    test_list_conversations()
    test_conversation_detail(request_id)
    test_analytics_overview()
    test_model_comparison()
    test_trends()
    test_export_csv()
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)
    print("\n📊 You can now:")
    print("   1. Visit http://localhost:8000/docs to see all endpoints")
    print("   2. View analytics at /analytics/conversations")
    print("   3. Export data at /analytics/export/csv")


if __name__ == "__main__":
    main()
