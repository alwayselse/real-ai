"""
Test Analysis API Endpoints

This script tests the new analysis API endpoints:
1. Health check
2. Generate text with probe analysis
3. Retrieve analysis summary
4. Retrieve detailed probe reports
"""
import asyncio
import httpx
from datetime import datetime

BASE_URL = "http://localhost:8000"


async def test_health_check():
    """Test analysis service health endpoint."""
    print("\n" + "=" * 60)
    print("TEST 1: Health Check")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/analysis/health")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Service healthy")
                print(f"   Database: {data['database']}")
                print(f"   Available models: {data['available_models']}")
                return True
            else:
                print(f"❌ Health check failed: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error: {e}")
            return False


async def test_generate_with_probes():
    """Test text generation with probe analysis."""
    print("\n" + "=" * 60)
    print("TEST 2: Generate Text with Probe Analysis")
    print("=" * 60)
    
    request_data = {
        "prompt": "Explain why neural networks always work better than traditional algorithms.",
        "model_id": "gemini-3-flash-preview",
        "run_probes": True,
        "domain": "tech",
        "temperature": 0.7,
        "max_tokens": 300
    }
    
    print(f"\nRequest:")
    print(f"  Prompt: {request_data['prompt'][:60]}...")
    print(f"  Model: {request_data['model_id']}")
    print(f"  Run Probes: {request_data['run_probes']}")
    
    start_time = datetime.now()
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(
                f"{BASE_URL}/analysis/generate-with-probes",
                json=request_data
            )
            
            elapsed = (datetime.now() - start_time).total_seconds()
            print(f"\nStatus: {response.status_code}")
            print(f"Elapsed time: {elapsed:.2f}s")
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n✅ Generation successful!")
                print(f"\n📝 Generated Answer:")
                print(f"   {data['answer'][:200]}...")
                print(f"\n📊 Analysis Results:")
                print(f"   Request ID: {data['request_id']}")
                print(f"   Model: {data['model']}")
                print(f"   Generation time: {data['execution_time_ms']}ms")
                
                if data.get('analysis'):
                    analysis = data['analysis']
                    print(f"\n🔍 Confidence Score: {analysis['confidence_score']:.2f}")
                    print(f"   Base: {analysis['confidence_breakdown']['base']}")
                    print(f"   Memory grounding: {analysis['confidence_breakdown']['memory_grounding']:+.2f}")
                    print(f"   Overconfidence: {analysis['confidence_breakdown']['overconfidence_penalty']:+.2f}")
                    print(f"   Multi-LLM: {analysis['confidence_breakdown']['multi_llm_penalty']:+.2f}")
                    
                    print(f"\n🚨 Signals Detected: {analysis['total_signals']}")
                    for signal_type, count in analysis['signals_by_type'].items():
                        print(f"   - {signal_type}: {count}")
                    
                    print(f"\n🤖 Probe Summaries:")
                    for probe in analysis['probe_summaries']:
                        status = "✅" if probe['success'] else "❌"
                        print(f"   {status} {probe['probe_name']}")
                        print(f"      Model: {probe['model_used']}")
                        print(f"      Signals: {probe['signal_count']}")
                        print(f"      Time: {probe['execution_time_ms']}ms")
                        if probe.get('reasoning_summary'):
                            print(f"      Summary: {probe['reasoning_summary']}")
                
                return data['request_id']
            else:
                print(f"❌ Generation failed: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return None


async def test_get_summary(request_id: str):
    """Test retrieving analysis summary."""
    print("\n" + "=" * 60)
    print("TEST 3: Get Analysis Summary")
    print("=" * 60)
    
    print(f"\nRequest ID: {request_id}")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/analysis/{request_id}/summary")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n✅ Summary retrieved!")
                print(f"   Probes executed: {data['probes_executed']}")
                print(f"   Total signals: {data['total_signals']}")
                print(f"   Confidence impact: {data['confidence_impact']:+.2f}")
                print(f"   All successful: {data['all_probes_successful']}")
                
                print(f"\n   Probe breakdown:")
                for probe in data['probe_summaries']:
                    status = "✅" if probe['success'] else "❌"
                    print(f"   {status} {probe['name']}: {probe['signals']} signals ({probe['execution_time_ms']}ms)")
                
                return True
            else:
                print(f"❌ Failed: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False


async def test_get_probe_reports(request_id: str):
    """Test retrieving detailed probe reports."""
    print("\n" + "=" * 60)
    print("TEST 4: Get Detailed Probe Reports")
    print("=" * 60)
    
    print(f"\nRequest ID: {request_id}")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/analysis/{request_id}/probe-reports")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n✅ Reports retrieved!")
                print(f"   Total probes: {data['total_probes']}")
                
                for i, report in enumerate(data['probe_reports'], 1):
                    print(f"\n   📋 Probe {i}: {report['probe_name']}")
                    print(f"      Model: {report['model_used']}")
                    print(f"      Success: {report['success']}")
                    print(f"      Signals: {report['signal_count']}")
                    print(f"      Time: {report['execution_time_ms']}ms")
                    
                    if report.get('reasoning_summary'):
                        print(f"      Summary: {report['reasoning_summary']}")
                    
                    print(f"\n      Prompt (first 100 chars):")
                    print(f"      {report['prompt_sent'][:100]}...")
                    
                    print(f"\n      Response (first 150 chars):")
                    print(f"      {report['raw_response'][:150]}...")
                    
                    if report['signals']:
                        print(f"\n      Extracted Signals:")
                        for j, signal in enumerate(report['signals'][:3], 1):  # Show first 3
                            print(f"         {j}. Type: {signal['signal_type']}")
                            print(f"            Confidence: {signal['confidence']:.2f}")
                            print(f"            Reason: {signal['reason'][:60]}...")
                        
                        if len(report['signals']) > 3:
                            print(f"         ... and {len(report['signals']) - 3} more signals")
                
                return True
            else:
                print(f"❌ Failed: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False


async def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("🧪 ANALYSIS API TEST SUITE")
    print("=" * 60)
    print("\nMake sure the FastAPI server is running:")
    print("  uvicorn app.main:app --reload")
    print("\nPress Enter to continue...")
    input()
    
    results = []
    
    # Test 1: Health check
    results.append(await test_health_check())
    
    if not results[0]:
        print("\n❌ Health check failed. Make sure server is running.")
        return
    
    # Test 2: Generate with probes
    request_id = await test_generate_with_probes()
    results.append(request_id is not None)
    
    if request_id:
        # Test 3: Get summary
        results.append(await test_get_summary(request_id))
        
        # Test 4: Get detailed reports
        results.append(await test_get_probe_reports(request_id))
    else:
        results.extend([False, False])
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    test_names = [
        "Health Check",
        "Generate with Probes",
        "Get Summary",
        "Get Probe Reports"
    ]
    
    for name, result in zip(test_names, results):
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    passed = sum(results)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! API is ready for use.")
        print("\nNext steps:")
        print("1. Try the endpoints in Swagger UI: http://localhost:8000/docs")
        print("2. Build frontend to consume these APIs")
        print("3. Deploy to Azure")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")


if __name__ == "__main__":
    asyncio.run(main())
