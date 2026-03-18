"""
Simple Diagnostic Test - Check AI Scoring System
"""

import requests
import json

def test_simple_query():
    """Test with the simplest possible query"""
    
    payload = {
        "prompt": "What is 2 + 2?",
        "model_id": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
        "run_probes": True,
        "domain": "general",
        "temperature": 0.7,
        "max_tokens": 100
    }
    
    print("=" * 100)
    print("DIAGNOSTIC TEST - AI-Based Confidence Scoring")
    print("=" * 100)
    print(f"\nQuery: {payload['prompt']}")
    print(f"Model: {payload['model_id']}")
    print("\nSending request...")
    
    try:
        response = requests.post(
            "http://localhost:8000/analysis/generate-with-probes",
            json=payload,
            timeout=120
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"\nERROR RESPONSE:")
            print(response.text)
            return None
        
        data = response.json()
        
        print("\n" + "=" * 100)
        print("SUCCESS!")
        print("=" * 100)
        
        print(f"\nAnswer: {data.get('answer', 'N/A')}")
        
        analysis = data.get("analysis")
        if analysis:
            print(f"\nConfidence Score: {analysis.get('confidence_score', 'N/A')}")
            
            breakdown = analysis.get("confidence_breakdown", {})
            evaluations = breakdown.get("evaluations", [])
            
            if evaluations:
                print(f"\nAI Evaluators (Total: {len(evaluations)}):")
                print("-" * 100)
                for i, ev in enumerate(evaluations, 1):
                    print(f"\n{i}. {ev.get('evaluator', 'Unknown')}")
                    print(f"   Model: {ev.get('model', 'Unknown')}")
                    print(f"   Score: {ev.get('score', 'N/A')}/100")
                    print(f"   Reasoning: {ev.get('reasoning', 'N/A')}")
                
                print("\n" + "-" * 100)
                avg = sum(e.get('score', 0) for e in evaluations) / len(evaluations) if evaluations else 0
                print(f"Average Score: {avg:.1f}/100 = {avg/100:.2f} confidence")
            else:
                print("\n⚠️  No evaluations in response")
                print(f"Explanation: {breakdown.get('explanation', 'N/A')}")
            
            print(f"\nProbe Signals: {analysis.get('total_signals', 0)}")
            print(f"Signals by Type: {json.dumps(analysis.get('signals_by_type', {}), indent=2)}")
        else:
            print("\n⚠️  No analysis in response")
        
        return data
        
    except requests.exceptions.Timeout:
        print("\n❌ REQUEST TIMEOUT (120s)")
        return None
    except requests.exceptions.ConnectionError as e:
        print(f"\n❌ CONNECTION ERROR: {e}")
        print("Is the backend running on http://localhost:8000?")
        return None
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    test_simple_query()
