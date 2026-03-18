"""
Test New High-Parameter Cloudflare Models
Tests all 4 models: 70B, 30B, 24B, 17B
"""
import requests
import time
from datetime import datetime


def test_model(model_id: str, display_name: str, base_url: str = "http://localhost:8000"):
    """Test a specific model"""
    print(f"\n{'='*80}")
    print(f"Testing: {display_name}")
    print(f"Model ID: {model_id}")
    print('='*80)
    
    payload = {
        "prompt": "Explain neural networks in 2 sentences.",
        "model_id": model_id,
        "run_probes": False,
        "domain": "general",
        "temperature": 0.7,
        "max_tokens": 150
    }
    
    try:
        start = time.time()
        response = requests.post(
            f"{base_url}/analysis/generate-with-probes",
            json=payload,
            timeout=30
        )
        elapsed = time.time() - start
        
        if response.status_code == 200:
            data = response.json()
            answer = data.get('answer', '')
            
            print(f"✅ SUCCESS")
            print(f"⏱️  Response Time: {elapsed:.2f}s")
            print(f"📝 Answer Length: {len(answer)} chars")
            print(f"📄 Answer Preview: {answer[:200]}...")
            
            return {
                "status": "PASS",
                "time": elapsed,
                "answer_length": len(answer),
                "model": model_id
            }
        else:
            print(f"❌ FAILED - HTTP {response.status_code}")
            print(f"Error: {response.text[:200]}")
            return {
                "status": "FAIL",
                "error": response.text[:200],
                "model": model_id
            }
    except Exception as e:
        print(f"💥 ERROR: {e}")
        return {
            "status": "ERROR",
            "error": str(e),
            "model": model_id
        }


def test_all_models():
    """Test all 4 high-parameter models"""
    
    models = [
        ("@cf/meta/llama-3.3-70b-instruct-fp8-fast", "Llama 3.3 70B (Fastest)"),
        ("@cf/qwen/qwen3-30b-a3b-fp8", "Qwen 3 30B (High Performance)"),
        ("@cf/mistralai/mistral-small-3.1-24b-instruct", "Mistral Small 3.1 24B"),
        ("@cf/meta/llama-4-scout-17b-16e-instruct", "Llama 4 Scout 17B Multimodal"),
    ]
    
    print("\n" + "="*80)
    print("TESTING ALL NEW CLOUDFLARE MODELS")
    print("="*80)
    
    results = []
    for model_id, display_name in models:
        result = test_model(model_id, display_name)
        results.append(result)
        time.sleep(2)  # Brief pause between tests
    
    # Summary
    print("\n\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] in ["FAIL", "ERROR"])
    
    print(f"\n✅ Passed: {passed}/{len(results)}")
    print(f"❌ Failed: {failed}/{len(results)}")
    
    if passed == len(results):
        print("\n🎉 ALL MODELS WORKING PERFECTLY!")
    
    # Detailed results
    print("\nDetailed Results:")
    for result in results:
        if result["status"] == "PASS":
            print(f"  ✅ {result['model'][:50]}: {result['time']:.2f}s")
        else:
            print(f"  ❌ {result['model'][:50]}: {result.get('error', 'Unknown error')[:50]}")
    
    return results


def test_with_probes():
    """Test generation WITH hallucination probes using Llama 70B"""
    print("\n\n" + "="*80)
    print("TESTING WITH HALLUCINATION PROBES")
    print("Using: Llama 3.3 70B as primary + 3 probe models")
    print("="*80)
    
    payload = {
        "prompt": "Who invented the internet?",
        "model_id": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
        "run_probes": True,
        "domain": "general",
        "temperature": 0.7,
        "max_tokens": 300
    }
    
    try:
        print("\n⏳ Running (this takes ~20-30 seconds)...")
        start = time.time()
        
        response = requests.post(
            "http://localhost:8000/analysis/generate-with-probes",
            json=payload,
            timeout=120
        )
        
        elapsed = time.time() - start
        
        if response.status_code == 200:
            data = response.json()
            analysis = data.get('analysis', {})
            
            print(f"\n✅ SUCCESS!")
            print(f"⏱️  Total Time: {elapsed:.2f}s")
            print(f"\n📝 Answer: {data.get('answer', '')[:200]}...")
            
            if analysis:
                print(f"\n📊 Analysis Results:")
                print(f"  - Confidence Score: {analysis.get('confidence_score', 'N/A')}")
                print(f"  - Total Signals: {analysis.get('total_signals', 0)}")
                print(f"  - Probes Run: {len(analysis.get('probe_summaries', []))}")
                
                print(f"\n  Probe Performance:")
                for probe in analysis.get('probe_summaries', []):
                    print(f"    • {probe['probe_name']}: {probe['signal_count']} signals in {probe['execution_time_ms']}ms")
            
            return True
        else:
            print(f"\n❌ FAILED - HTTP {response.status_code}")
            print(f"Error: {response.text[:300]}")
            return False
            
    except Exception as e:
        print(f"\n💥 ERROR: {e}")
        return False


if __name__ == "__main__":
    # Test all models without probes
    results = test_all_models()
    
    # Test full pipeline with probes
    probe_result = test_with_probes()
    
    print("\n\n" + "="*80)
    print("FINAL STATUS")
    print("="*80)
    
    all_passed = all(r["status"] == "PASS" for r in results) and probe_result
    
    if all_passed:
        print("✅ ALL TESTS PASSED - System fully operational with new models!")
    else:
        print("⚠️  Some tests failed - Review errors above")
    
    # Save results
    import json
    filename = f"model_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump({
            "model_tests": results,
            "probe_test": {"success": probe_result},
            "timestamp": datetime.now().isoformat()
        }, f, indent=2)
    
    print(f"\n📁 Results saved to: {filename}")
