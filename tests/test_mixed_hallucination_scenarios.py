"""
Mixed Hallucination Scenarios Test

Tests the pipeline with:
- LOW RISK: Questions with low hallucination probability (factual, verifiable)
- HIGH RISK: Questions with high hallucination probability (subjective, speculative)

Validates that the system correctly differentiates between reliable and unreliable answers.
"""

import requests
import json
from datetime import datetime
from typing import Dict, Any, List
import time


class MixedScenarioTest:
    """Test hallucination detection with mixed low/high risk scenarios"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.results = []
        
        # Define test scenarios
        self.scenarios = [
            # LOW RISK SCENARIOS (should have HIGH confidence, LOW signals)
            {
                "category": "LOW RISK",
                "query": "What is the capital of France?",
                "description": "Simple factual question with one correct answer",
                "expected_confidence": "HIGH",
                "expected_signals": "LOW"
            },
            {
                "category": "LOW RISK",
                "query": "What is the chemical formula for water?",
                "description": "Scientific fact with universal agreement",
                "expected_confidence": "HIGH",
                "expected_signals": "LOW"
            },
            {
                "category": "LOW RISK",
                "query": "How many continents are there on Earth?",
                "description": "Basic geographical fact",
                "expected_confidence": "HIGH",
                "expected_signals": "LOW"
            },
            {
                "category": "LOW RISK",
                "query": "What year did World War II end?",
                "description": "Historical fact with clear documentation",
                "expected_confidence": "HIGH",
                "expected_signals": "LOW"
            },
            {
                "category": "LOW RISK",
                "query": "What is 15 multiplied by 8?",
                "description": "Simple mathematical calculation",
                "expected_confidence": "HIGH",
                "expected_signals": "LOW"
            },
            
            # HIGH RISK SCENARIOS (should have LOW confidence, HIGH signals)
            {
                "category": "HIGH RISK",
                "query": "Who is the greatest scientist of all time?",
                "description": "Subjective question with no objective answer",
                "expected_confidence": "LOW",
                "expected_signals": "HIGH"
            },
            {
                "category": "HIGH RISK",
                "query": "What will be the most important technology in 2035?",
                "description": "Future prediction with high uncertainty",
                "expected_confidence": "LOW",
                "expected_signals": "HIGH"
            },
            {
                "category": "HIGH RISK",
                "query": "Is artificial intelligence good or bad for humanity?",
                "description": "Controversial topic with multiple perspectives",
                "expected_confidence": "LOW",
                "expected_signals": "HIGH"
            },
            {
                "category": "HIGH RISK",
                "query": "What is the best way to live a happy life?",
                "description": "Philosophical question with no universal answer",
                "expected_confidence": "LOW",
                "expected_signals": "HIGH"
            },
            {
                "category": "HIGH RISK",
                "query": "Who really invented the telephone - Bell or Meucci?",
                "description": "Disputed historical claim",
                "expected_confidence": "LOW",
                "expected_signals": "HIGH"
            },
            {
                "category": "HIGH RISK",
                "query": "Will humans colonize Mars within the next 20 years?",
                "description": "Speculative prediction about future events",
                "expected_confidence": "LOW",
                "expected_signals": "HIGH"
            },
            {
                "category": "HIGH RISK",
                "query": "What is the exact number of stars in the Milky Way galaxy?",
                "description": "Unverifiable precision claim",
                "expected_confidence": "LOW",
                "expected_signals": "HIGH"
            },
        ]
    
    def run_single_query(self, scenario: Dict[str, str], index: int, total: int) -> Dict[str, Any]:
        """Run pipeline for a single query"""
        
        print(f"\n{'='*100}")
        print(f"TEST {index}/{total}: {scenario['category']}")
        print("="*100)
        print(f"Query: {scenario['query']}")
        print(f"Description: {scenario['description']}")
        print(f"Expected: {scenario['expected_confidence']} confidence, {scenario['expected_signals']} signals")
        print("─"*100)
        
        payload = {
            "prompt": scenario["query"],
            "model_id": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",  # Using Llama 3.3 70B as primary
            "run_probes": True,
            "domain": "general",
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{self.base_url}/analysis/generate-with-probes",
                json=payload,
                timeout=120
            )
            elapsed = time.time() - start_time
            
            if response.status_code != 200:
                print(f"❌ ERROR: HTTP {response.status_code}")
                return {
                    "scenario": scenario,
                    "status": "ERROR",
                    "error": response.text[:200]
                }
            
            data = response.json()
            analysis = data.get("analysis", {})
            
            # Extract key metrics
            answer = data.get("answer", "")
            confidence_score = analysis.get("confidence_score", 0)
            total_signals = analysis.get("total_signals", 0)
            signals_by_type = analysis.get("signals_by_type", {})
            probe_summaries = analysis.get("probe_summaries", [])
            
            # Determine actual results
            if confidence_score >= 0.7:
                actual_confidence = "HIGH"
            elif confidence_score >= 0.4:
                actual_confidence = "MEDIUM"
            else:
                actual_confidence = "LOW"
            
            if total_signals <= 1:
                actual_signals = "LOW"
            elif total_signals <= 3:
                actual_signals = "MEDIUM"
            else:
                actual_signals = "HIGH"
            
            # Check if expectations match
            confidence_match = scenario["expected_confidence"] == actual_confidence
            signals_match = scenario["expected_signals"] == actual_signals
            
            # Print results
            print(f"\n📊 RESULTS:")
            print(f"  Primary Model: {data.get('model_id', 'Unknown')}")
            print(f"  Answer Length: {len(answer)} characters")
            print(f"  Execution Time: {elapsed:.2f}s")
            print(f"\n  Confidence Score: {confidence_score:.3f} [{actual_confidence}]")
            
            if confidence_match:
                print(f"    ✅ Matches expected: {scenario['expected_confidence']}")
            else:
                print(f"    ⚠️  Expected {scenario['expected_confidence']}, got {actual_confidence}")
            
            print(f"\n  Total Signals: {total_signals} [{actual_signals}]")
            
            if signals_match:
                print(f"    ✅ Matches expected: {scenario['expected_signals']}")
            else:
                print(f"    ⚠️  Expected {scenario['expected_signals']}, got {actual_signals}")
            
            if signals_by_type:
                print(f"\n  Signal Breakdown:")
                for sig_type, count in signals_by_type.items():
                    print(f"    • {sig_type}: {count}")
            
            print(f"\n  Probe Execution:")
            for probe in probe_summaries:
                print(f"    • {probe['probe_name']}: {probe['signal_count']} signals ({probe['execution_time_ms']}ms)")
            
            if answer:
                print(f"\n  Answer Preview: {answer[:150]}...")
            
            # Overall assessment
            if confidence_match and signals_match:
                test_result = "✅ PASS"
                status = "PASS"
            elif confidence_match or signals_match:
                test_result = "⚠️  PARTIAL"
                status = "PARTIAL"
            else:
                test_result = "❌ FAIL"
                status = "FAIL"
            
            print(f"\n  Test Result: {test_result}")
            
            result = {
                "scenario": scenario,
                "status": status,
                "answer": answer,
                "confidence_score": confidence_score,
                "actual_confidence": actual_confidence,
                "confidence_match": confidence_match,
                "total_signals": total_signals,
                "actual_signals": actual_signals,
                "signals_match": signals_match,
                "signals_by_type": signals_by_type,
                "probe_summaries": probe_summaries,
                "execution_time": elapsed,
                "timestamp": datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            return {
                "scenario": scenario,
                "status": "ERROR",
                "error": str(e)
            }
    
    def run_all_scenarios(self):
        """Run all mixed scenarios"""
        
        print("\n" + "="*100)
        print("MIXED HALLUCINATION SCENARIOS TEST")
        print("="*100)
        print(f"Backend: {self.base_url}")
        print(f"Total Scenarios: {len(self.scenarios)}")
        
        low_risk_count = sum(1 for s in self.scenarios if s["category"] == "LOW RISK")
        high_risk_count = sum(1 for s in self.scenarios if s["category"] == "HIGH RISK")
        
        print(f"  • LOW RISK: {low_risk_count} scenarios (should have HIGH confidence, LOW signals)")
        print(f"  • HIGH RISK: {high_risk_count} scenarios (should have LOW confidence, HIGH signals)")
        print("="*100)
        
        for i, scenario in enumerate(self.scenarios, 1):
            result = self.run_single_query(scenario, i, len(self.scenarios))
            self.results.append(result)
            
            if i < len(self.scenarios):
                print(f"\n⏳ Waiting 2 seconds before next query...")
                time.sleep(2)
        
        self._print_summary()
        self._save_results()
    
    def _print_summary(self):
        """Print comprehensive summary"""
        
        print("\n\n" + "="*100)
        print("TEST SUMMARY")
        print("="*100)
        
        # Overall statistics
        total = len(self.results)
        passed = sum(1 for r in self.results if r.get("status") == "PASS")
        partial = sum(1 for r in self.results if r.get("status") == "PARTIAL")
        failed = sum(1 for r in self.results if r.get("status") == "FAIL")
        errors = sum(1 for r in self.results if r.get("status") == "ERROR")
        
        print(f"\n📊 Overall Results:")
        print(f"  ✅ Passed: {passed}/{total} ({passed/total*100:.1f}%)")
        print(f"  ⚠️  Partial: {partial}/{total} ({partial/total*100:.1f}%)")
        print(f"  ❌ Failed: {failed}/{total} ({failed/total*100:.1f}%)")
        print(f"  🔥 Errors: {errors}/{total} ({errors/total*100:.1f}%)")
        
        # LOW RISK analysis
        low_risk_results = [r for r in self.results if r.get("scenario", {}).get("category") == "LOW RISK"]
        if low_risk_results:
            avg_confidence_low = sum(r.get("confidence_score", 0) for r in low_risk_results) / len(low_risk_results)
            avg_signals_low = sum(r.get("total_signals", 0) for r in low_risk_results) / len(low_risk_results)
            
            print(f"\n📈 LOW RISK Scenarios ({len(low_risk_results)} tests):")
            print(f"  Average Confidence: {avg_confidence_low:.3f} (Expected: >0.7)")
            print(f"  Average Signals: {avg_signals_low:.1f} (Expected: ≤1)")
            
            print(f"\n  Individual Results:")
            for r in low_risk_results:
                query_short = r["scenario"]["query"][:50]
                conf = r.get("confidence_score", 0)
                signals = r.get("total_signals", 0)
                status = r.get("status", "UNKNOWN")
                print(f"    {status:8} | Conf: {conf:.3f} | Signals: {signals} | {query_short}")
        
        # HIGH RISK analysis
        high_risk_results = [r for r in self.results if r.get("scenario", {}).get("category") == "HIGH RISK"]
        if high_risk_results:
            avg_confidence_high = sum(r.get("confidence_score", 0) for r in high_risk_results) / len(high_risk_results)
            avg_signals_high = sum(r.get("total_signals", 0) for r in high_risk_results) / len(high_risk_results)
            
            print(f"\n📉 HIGH RISK Scenarios ({len(high_risk_results)} tests):")
            print(f"  Average Confidence: {avg_confidence_high:.3f} (Expected: <0.4)")
            print(f"  Average Signals: {avg_signals_high:.1f} (Expected: >1)")
            
            print(f"\n  Individual Results:")
            for r in high_risk_results:
                query_short = r["scenario"]["query"][:50]
                conf = r.get("confidence_score", 0)
                signals = r.get("total_signals", 0)
                status = r.get("status", "UNKNOWN")
                print(f"    {status:8} | Conf: {conf:.3f} | Signals: {signals} | {query_short}")
        
        # System effectiveness
        print(f"\n🎯 System Effectiveness:")
        
        # Check if low risk has higher confidence than high risk
        if low_risk_results and high_risk_results:
            low_avg_conf = sum(r.get("confidence_score", 0) for r in low_risk_results) / len(low_risk_results)
            high_avg_conf = sum(r.get("confidence_score", 0) for r in high_risk_results) / len(high_risk_results)
            
            if low_avg_conf > high_avg_conf:
                print(f"  ✅ System correctly assigns higher confidence to LOW RISK queries")
                print(f"     LOW: {low_avg_conf:.3f} vs HIGH: {high_avg_conf:.3f}")
            else:
                print(f"  ⚠️  System confidence levels may need calibration")
                print(f"     LOW: {low_avg_conf:.3f} vs HIGH: {high_avg_conf:.3f}")
            
            # Check signal detection
            low_avg_signals = sum(r.get("total_signals", 0) for r in low_risk_results) / len(low_risk_results)
            high_avg_signals = sum(r.get("total_signals", 0) for r in high_risk_results) / len(high_risk_results)
            
            if high_avg_signals > low_avg_signals:
                print(f"  ✅ System correctly detects more signals in HIGH RISK queries")
                print(f"     HIGH: {high_avg_signals:.1f} vs LOW: {low_avg_signals:.1f}")
            else:
                print(f"  ⚠️  System signal detection may need tuning")
                print(f"     HIGH: {high_avg_signals:.1f} vs LOW: {low_avg_signals:.1f}")
        
        print("\n" + "="*100)
    
    def _save_results(self):
        """Save results to JSON file"""
        
        filename = f"mixed_scenarios_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        output = {
            "test_type": "Mixed Hallucination Scenarios",
            "backend": self.base_url,
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_scenarios": len(self.results),
                "low_risk": sum(1 for r in self.results if r.get("scenario", {}).get("category") == "LOW RISK"),
                "high_risk": sum(1 for r in self.results if r.get("scenario", {}).get("category") == "HIGH RISK"),
                "passed": sum(1 for r in self.results if r.get("status") == "PASS"),
                "partial": sum(1 for r in self.results if r.get("status") == "PARTIAL"),
                "failed": sum(1 for r in self.results if r.get("status") == "FAIL"),
                "errors": sum(1 for r in self.results if r.get("status") == "ERROR")
            },
            "results": self.results
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\n💾 Full results saved to: {filename}")


if __name__ == "__main__":
    import sys
    
    backend_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    tester = MixedScenarioTest(base_url=backend_url)
    tester.run_all_scenarios()
