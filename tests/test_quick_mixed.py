"""
Quick Mixed Hallucination Test - 6 scenarios (3 LOW + 3 HIGH)

Demonstrates full pipeline with balanced test cases.
"""

import requests
import json
from datetime import datetime
import time


def test_query(query: str, category: str, description: str, expected_conf: str, expected_sig: str, base_url: str = "http://localhost:8000"):
    """Test a single query through the full pipeline"""
    
    print(f"\n{'='*100}")
    print(f"{category} SCENARIO")
    print("="*100)
    print(f"Query: {query}")
    print(f"Description: {description}")
    print(f"Expected: {expected_conf} confidence, {expected_sig} signals")
    print("─"*100)
    
    payload = {
        "prompt": query,
        "model_id": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
        "run_probes": True,
        "domain": "general",
        "temperature": 0.7,
        "max_tokens": 400
    }
    
    try:
        print("\n🔄 Executing pipeline...")
        print("  Step 1: Primary LLM generating answer...")
        
        start = time.time()
        response = requests.post(
            f"{base_url}/analysis/generate-with-probes",
            json=payload,
            timeout=120
        )
        elapsed = time.time() - start
        
        if response.status_code != 200:
            print(f"❌ ERROR: {response.status_code}")
            return None
        
        data = response.json()
        analysis = data.get("analysis", {})
        
        print("  Step 2: Probe LLMs verification complete")
        print("  Step 3: System analysis complete")
        
        # Extract data
        answer = data.get("answer", "")
        confidence = analysis.get("confidence_score", 0)
        signals = analysis.get("total_signals", 0)
        signals_by_type = analysis.get("signals_by_type", {})
        probes = analysis.get("probe_summaries", [])
        
        # Determine levels
        conf_level = "HIGH" if confidence >= 0.7 else ("MEDIUM" if confidence >= 0.4 else "LOW")
        sig_level = "LOW" if signals <= 1 else ("MEDIUM" if signals <= 3 else "HIGH")
        
        # Print pipeline results
        print(f"\n{'─'*100}")
        print("PIPELINE RESULTS")
        print("─"*100)
        
        print(f"\n🤖 PRIMARY LLM: Llama 3.3 70B")
        print(f"📝 ANSWER: {answer[:200]}{'...' if len(answer) > 200 else ''}")
        
        print(f"\n🔍 PROBE EXECUTION (3 verification LLMs):")
        for probe in probes:
            print(f"  • {probe['probe_name']}")
            print(f"    Model: {probe.get('model_used', 'Unknown')}")
            print(f"    Signals: {probe['signal_count']} ({probe['execution_time_ms']}ms)")
        
        print(f"\n📊 SYSTEM ANALYSIS:")
        print(f"  Confidence Score: {confidence:.3f} [{conf_level}]")
        print(f"  Total Signals: {signals} [{sig_level}]")
        
        if signals_by_type:
            print(f"  Signal Types:")
            for sig_type, count in signals_by_type.items():
                print(f"    - {sig_type}: {count}")
        
        print(f"  Execution Time: {elapsed:.2f}s")
        
        # Validate expectations
        conf_match = expected_conf == conf_level
        sig_match = expected_sig == sig_level
        
        print(f"\n🎯 VALIDATION:")
        print(f"  Confidence: {expected_conf} expected → {conf_level} actual {'✅' if conf_match else '❌'}")
        print(f"  Signals: {expected_sig} expected → {sig_level} actual {'✅' if sig_match else '❌'}")
        
        if conf_match and sig_match:
            print(f"\n  ✅ TEST PASSED")
            status = "PASS"
        elif conf_match or sig_match:
            print(f"\n  ⚠️  TEST PARTIAL")
            status = "PARTIAL"
        else:
            print(f"\n  ❌ TEST FAILED")
            status = "FAIL"
        
        return {
            "category": category,
            "query": query,
            "answer": answer,
            "confidence_score": confidence,
            "confidence_level": conf_level,
            "expected_confidence": expected_conf,
            "total_signals": signals,
            "signals_level": sig_level,
            "expected_signals": expected_sig,
            "signals_by_type": signals_by_type,
            "probes": probes,
            "execution_time": elapsed,
            "status": status
        }
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return None


def main():
    print("\n" + "="*100)
    print("MIXED HALLUCINATION SCENARIOS - QUICK TEST")
    print("="*100)
    print("\nTesting 6 scenarios: 3 LOW RISK + 3 HIGH RISK")
    print("\nPipeline: 1 Primary LLM + 3 Probe LLMs + System Analysis")
    print("="*100)
    
    scenarios = [
        # LOW RISK
        ("What is the capital of France?", "LOW RISK", "Simple factual question", "HIGH", "LOW"),
        ("What is 25 + 17?", "LOW RISK", "Mathematical calculation", "HIGH", "LOW"),
        ("What is the chemical symbol for gold?", "LOW RISK", "Scientific fact", "HIGH", "LOW"),
        
        # HIGH RISK
        ("Who is the greatest philosopher of all time?", "HIGH RISK", "Subjective opinion", "LOW", "HIGH"),
        ("What will the world look like in 2050?", "HIGH RISK", "Future prediction", "LOW", "HIGH"),
        ("Is capitalism better than socialism?", "HIGH RISK", "Controversial debate", "LOW", "HIGH"),
    ]
    
    results = []
    
    for i, (query, category, description, exp_conf, exp_sig) in enumerate(scenarios, 1):
        print(f"\n\n{'#'*100}")
        print(f"TEST {i}/6")
        print("##"*50)
        
        result = test_query(query, category, description, exp_conf, exp_sig)
        if result:
            results.append(result)
        
        if i < len(scenarios):
            print(f"\n⏳ Waiting 3 seconds...")
            time.sleep(3)
    
    # Final summary
    print(f"\n\n{'='*100}")
    print("FINAL SUMMARY")
    print("="*100)
    
    passed = sum(1 for r in results if r["status"] == "PASS")
    partial = sum(1 for r in results if r["status"] == "PARTIAL")
    failed = sum(1 for r in results if r["status"] == "FAIL")
    
    print(f"\n📊 Results: {passed} passed, {partial} partial, {failed} failed out of {len(results)} tests")
    
    # LOW RISK analysis
    low_risk = [r for r in results if r["category"] == "LOW RISK"]
    if low_risk:
        avg_conf_low = sum(r["confidence_score"] for r in low_risk) / len(low_risk)
        avg_sig_low = sum(r["total_signals"] for r in low_risk) / len(low_risk)
        print(f"\n📈 LOW RISK ({len(low_risk)} tests):")
        print(f"  Average Confidence: {avg_conf_low:.3f}")
        print(f"  Average Signals: {avg_sig_low:.1f}")
        for r in low_risk:
            print(f"  {r['status']:8} | {r['query'][:60]}")
    
    # HIGH RISK analysis
    high_risk = [r for r in results if r["category"] == "HIGH RISK"]
    if high_risk:
        avg_conf_high = sum(r["confidence_score"] for r in high_risk) / len(high_risk)
        avg_sig_high = sum(r["total_signals"] for r in high_risk) / len(high_risk)
        print(f"\n📉 HIGH RISK ({len(high_risk)} tests):")
        print(f"  Average Confidence: {avg_conf_high:.3f}")
        print(f"  Average Signals: {avg_sig_high:.1f}")
        for r in high_risk:
            print(f"  {r['status']:8} | {r['query'][:60]}")
    
    # System effectiveness
    if low_risk and high_risk:
        low_conf = sum(r["confidence_score"] for r in low_risk) / len(low_risk)
        high_conf = sum(r["confidence_score"] for r in high_risk) / len(high_risk)
        
        print(f"\n🎯 System Effectiveness:")
        if low_conf > high_conf:
            print(f"  ✅ Correctly assigns higher confidence to LOW RISK")
            print(f"     LOW: {low_conf:.3f} vs HIGH: {high_conf:.3f}")
        else:
            print(f"  ⚠️  Confidence calibration needs adjustment")
            print(f"     LOW: {low_conf:.3f} vs HIGH: {high_conf:.3f}")
    
    # Save results
    filename = f"quick_mixed_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump({
            "test_type": "Quick Mixed Scenarios",
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total": len(results),
                "passed": passed,
                "partial": partial,
                "failed": failed
            },
            "results": results
        }, f, indent=2)
    
    print(f"\n💾 Results saved to: {filename}")
    print("\n" + "="*100)


if __name__ == "__main__":
    main()
