"""
Test Cloudflare Models Specifically
Since Gemini has location restrictions on Azure
"""
import requests
import json
from datetime import datetime


def test_cloudflare_generation():
    """Test generation with Cloudflare Llama model"""
    base_url = "https://real-ai-backend.azurewebsites.net"
    
    print("="*80)
    print("TESTING CLOUDFLARE LLAMA 3.1 MODEL")
    print("="*80)
    
    payload = {
        "prompt": "What is AI? Give a brief answer.",
        "model_id": "@cf/meta/llama-3.1-8b-instruct",
        "run_probes": True,
        "domain": "general",
        "temperature": 0.7,
        "max_tokens": 300
    }
    
    print("\n📤 Sending request...")
    print(f"Prompt: {payload['prompt']}")
    print(f"Model: {payload['model_id']}")
    print(f"Probes: {payload['run_probes']}")
    
    try:
        import time
        start = time.time()
        
        response = requests.post(
            f"{base_url}/analysis/generate-with-probes",
            json=payload,
            timeout=120
        )
        
        elapsed = time.time() - start
        
        print(f"\n⏱️  Response time: {elapsed:.2f}s")
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            print("\n✅ SUCCESS!")
            print(f"\n📝 Answer: {data.get('answer', 'N/A')}")
            
            if data.get('analysis'):
                analysis = data['analysis']
                print(f"\n📊 Analysis:")
                print(f"  - Confidence: {analysis.get('confidence_score', 'N/A')}")
                print(f"  - Total Signals: {analysis.get('total_signals', 0)}")
                print(f"  - Probes Run: {len(analysis.get('probe_summaries', []))}")
                
                if analysis.get('probe_summaries'):
                    print(f"\n  Probe Details:")
                    for probe in analysis['probe_summaries']:
                        print(f"    - {probe['probe_name']}: {probe['signal_count']} signals ({probe['execution_time_ms']}ms)")
            
            print(f"\n💾 Request ID: {data.get('request_id', 'N/A')}")
            
            # Save full response
            filename = f"cloudflare_test_response_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"\n📁 Full response saved to: {filename}")
            
            return True
        else:
            print(f"\n❌ FAILED!")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n💥 ERROR: {e}")
        return False


def test_simple_cloudflare():
    """Test without probes for faster response"""
    base_url = "https://real-ai-backend.azurewebsites.net"
    
    print("\n\n" + "="*80)
    print("TESTING CLOUDFLARE WITHOUT PROBES (FASTER)")
    print("="*80)
    
    payload = {
        "prompt": "Say hello",
        "model_id": "@cf/meta/llama-3.1-8b-instruct",
        "run_probes": False,
        "domain": "general",
        "temperature": 0.7,
        "max_tokens": 50
    }
    
    try:
        import time
        start = time.time()
        
        response = requests.post(
            f"{base_url}/analysis/generate-with-probes",
            json=payload,
            timeout=30
        )
        
        elapsed = time.time() - start
        
        print(f"\n⏱️  Response time: {elapsed:.2f}s")
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS!")
            print(f"📝 Answer: {data.get('answer', 'N/A')}")
            return True
        else:
            print(f"\n❌ FAILED!")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n💥 ERROR: {e}")
        return False


if __name__ == "__main__":
    # Run tests
    result1 = test_simple_cloudflare()
    result2 = test_cloudflare_generation()
    
    print("\n\n" + "="*80)
    print("FINAL RESULTS")
    print("="*80)
    print(f"Simple Test (No Probes): {'✅ PASSED' if result1 else '❌ FAILED'}")
    print(f"Full Test (With Probes): {'✅ PASSED' if result2 else '❌ FAILED'}")
    
    if result1 and result2:
        print("\n🎉 ALL TESTS PASSED! Cloudflare models working on Azure!")
    else:
        print("\n⚠️  Some tests failed. Check errors above.")
