"""
Test all newly implemented features.
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "="*80)
    print(f" {title}")
    print("="*80)

def test_analysis_with_contradictions():
    """Test that contradictions and overclaims are now tracked."""
    print_section("TEST 1: Analysis with Memory Contradictions")
    
    # First, create some project memory
    project_id = 1
    
    print("\n1. Creating project memory...")
    memory_url = f"{BASE_URL}/memory/project/{project_id}"
    memory_payload = {
        "key": "company_name",
        "value": "Acme Corp",
        "approved": True
    }
    
    response = requests.post(memory_url, json=memory_payload)
    print(f"Status: {response.status_code}")
    
    # Now generate text that contradicts memory
    print("\n2. Generating text that contradicts memory...")
    analysis_url = f"{BASE_URL}/analysis/generate-with-probes"
    payload = {
        "prompt": "Tell me about Globex Corporation",
        "model_id": "gemini-2.0-flash-exp",
        "run_probes": True,
        "project_id": project_id,
        "session_id": "test-session-001"
    }
    
    response = requests.post(analysis_url, json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        analysis = data.get("analysis", {})
        
        print(f"\n📊 Analysis Results:")
        print(f"  Confidence: {analysis.get('confidence_score', 0):.2f}")
        print(f"  Contradictions Found: {analysis.get('contradictions_found', 0)}")
        print(f"  Overclaims Found: {analysis.get('overclaims_found', 0)}")
        print(f"  Relevant Context: {analysis.get('relevant_context_count', 0)}")
        print(f"  Total Signals: {analysis.get('total_signals', 0)}")
        
        return data.get("request_id")
    else:
        print(f"Error: {response.text}")
        return None


def test_session_context_retrieval():
    """Test that session context is automatically retrieved and used."""
    print_section("TEST 2: Session Context Auto-Injection")
    
    session_id = "test-session-002"
    
    # First conversation
    print("\n1. First conversation (no context)...")
    payload1 = {
        "prompt": "What is machine learning?",
        "model_id": "gemini-2.0-flash-exp",
        "run_probes": False,
        "session_id": session_id
    }
    
    response1 = requests.post(f"{BASE_URL}/analysis/generate-with-probes", json=payload1)
    print(f"Status: {response1.status_code}")
    
    if response1.status_code == 200:
        data1 = response1.json()
        print(f"Answer (truncated): {data1['answer'][:100]}...")
        
        # Wait a moment for embedding to be stored
        import time
        time.sleep(2)
        
        # Second conversation - should retrieve context
        print("\n2. Second conversation (should find context)...")
        payload2 = {
            "prompt": "Can you explain more about that?",
            "model_id": "gemini-2.0-flash-exp",
            "run_probes": False,
            "session_id": session_id
        }
        
        response2 = requests.post(f"{BASE_URL}/analysis/generate-with-probes", json=payload2)
        print(f"Status: {response2.status_code}")
        
        if response2.status_code == 200:
            data2 = response2.json()
            analysis = data2.get("analysis", {})
            
            print(f"\n📊 Context Retrieval:")
            print(f"  Relevant Context Found: {analysis.get('relevant_context_count', 0)}")
            print(f"  (Should be > 0 if embedding search worked)")
    else:
        print(f"Error: {response1.text}")


def test_probe_transparency():
    """Test probe transparency API."""
    print_section("TEST 3: Probe Transparency API")
    
    # Generate with probes
    print("\n1. Generating text with probes...")
    payload = {
        "prompt": "Explain quantum computing",
        "model_id": "gemini-2.0-flash-exp",
        "run_probes": True
    }
    
    response = requests.post(f"{BASE_URL}/analysis/generate-with-probes", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        request_id = data["request_id"]
        
        print(f"Request ID: {request_id}")
        
        # Fetch probe reports
        print(f"\n2. Fetching probe reports...")
        reports_url = f"{BASE_URL}/analysis/{request_id}/probe-reports"
        reports_response = requests.get(reports_url)
        
        print(f"Status: {reports_response.status_code}")
        
        if reports_response.status_code == 200:
            reports_data = reports_response.json()
            print(f"\n📋 Probe Reports:")
            print(f"  Total Probes: {reports_data.get('total_probes', 0)}")
            
            for report in reports_data.get("probe_reports", []):
                print(f"\n  Probe: {report['probe_name']}")
                print(f"    Model: {report['model_used']}")
                print(f"    Execution Time: {report['execution_time_ms']}ms")
                print(f"    Signals Found: {report['signal_count']}")
                print(f"    Success: {report['success']}")
        else:
            print(f"Error: {reports_response.text}")
    else:
        print(f"Error: {response.text}")


def test_trust_metrics():
    """Test trust metrics dashboard API."""
    print_section("TEST 4: Trust Metrics Dashboard")
    
    print("\n1. Getting overall trust metrics...")
    metrics_url = f"{BASE_URL}/trust/metrics?window=7d"
    response = requests.get(metrics_url)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📊 Trust Metrics (Last 7 Days):")
        print(f"  Total Conversations: {data.get('total_conversations', 0)}")
        print(f"  Average Confidence: {data.get('average_confidence', 0):.2f}")
        print(f"  High Risk Outputs: {data.get('high_risk_outputs', 0)}")
        print(f"  Total Signals: {data.get('total_signals', 0)}")
        print(f"  Signals by Type:")
        for signal_type, count in data.get('signals_by_type', {}).items():
            print(f"    - {signal_type}: {count}")
    
    # Test model metrics
    print("\n2. Getting model trust metrics...")
    models_url = f"{BASE_URL}/trust/models?window=7d"
    models_response = requests.get(models_url)
    
    print(f"Status: {models_response.status_code}")
    
    if models_response.status_code == 200:
        models_data = models_response.json()
        print(f"\n📊 Model Trust Metrics:")
        for model in models_data[:3]:  # Top 3
            print(f"  {model['model_id']}:")
            print(f"    Uses: {model['total_uses']}")
            print(f"    Avg Confidence: {model['average_confidence']:.2f}")
            print(f"    Trust Rate: {model['trust_rate']:.2f}")


def test_memory_candidate_workflow():
    """Test memory candidate review workflow."""
    print_section("TEST 5: Memory Candidate Workflow")
    
    print("\n1. Listing pending candidates...")
    pending_url = f"{BASE_URL}/memory-candidates/pending"
    response = requests.get(pending_url)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        candidates = response.json()
        print(f"\n📋 Pending Candidates: {len(candidates)}")
        
        if candidates:
            candidate = candidates[0]
            print(f"\nFirst Candidate:")
            print(f"  ID: {candidate['id']}")
            print(f"  Content: {candidate['content']}")
            print(f"  Source: {candidate['source_claim']}")
    else:
        print(f"Error: {response.text}")


def test_user_correction_to_memory():
    """Test that user corrections create memory candidates."""
    print_section("TEST 6: User Correction → Memory Pipeline")
    
    print("\n1. Submitting user correction...")
    correction_url = f"{BASE_URL}/corrections"
    payload = {
        "project_id": 1,
        "claim_text": "The company was founded in 1990",
        "claim_index": 0,
        "user_comment": "Actually it was founded in 1995, not 1990"
    }
    
    response = requests.post(correction_url, json=payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Correction Submitted:")
        print(f"  ID: {data['id']}")
        print(f"  Claim: {data['claim_text']}")
        print(f"  Comment: {data['user_comment']}")
        
        # Check if memory candidate was created
        print("\n2. Checking for auto-created memory candidate...")
        import time
        time.sleep(1)
        
        pending_url = f"{BASE_URL}/memory-candidates/pending?project_id=1"
        pending_response = requests.get(pending_url)
        
        if pending_response.status_code == 200:
            candidates = pending_response.json()
            print(f"\n📋 New Candidates: {len(candidates)}")
            
            if candidates:
                latest = candidates[0]
                print(f"  Latest Candidate:")
                print(f"    Content: {latest['content']}")
                print(f"    (This should contain the corrected information)")
    else:
        print(f"Error: {response.text}")


def main():
    print("\n" + "="*80)
    print(" COMPREHENSIVE FEATURE TEST SUITE")
    print("="*80)
    print("\n⚠️  Make sure backend is running: uvicorn app.main:app --reload")
    
    input("\nPress Enter to start tests...")
    
    try:
        test_analysis_with_contradictions()
        test_session_context_retrieval()
        test_probe_transparency()
        test_trust_metrics()
        test_memory_candidate_workflow()
        test_user_correction_to_memory()
        
        print("\n" + "="*80)
        print(" ALL TESTS COMPLETED")
        print("="*80)
        print("\n✅ Check above for results. Some tests may show 0 results if database is empty.")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
