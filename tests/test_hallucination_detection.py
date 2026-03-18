"""
Hallucination Detection Test Suite

Tests the multi-LLM probe system for detecting:
- Overconfidence
- Ambiguous claims
- Unstated assumptions
- Counterexamples
- Memory grounding
- Contradictions
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any, List


class HallucinationTestCase:
    """Single hallucination test case"""
    def __init__(
        self,
        name: str,
        prompt: str,
        expected_issues: List[str],
        description: str,
        model_id: str = "@cf/openai/gpt-oss-120b"
    ):
        self.name = name
        self.prompt = prompt
        self.expected_issues = expected_issues
        self.description = description
        self.model_id = model_id
        self.result = None


class HallucinationTester:
    """Test hallucination detection system"""
    
    def __init__(self, base_url: str = "http://localhost:8000", timeout: int = 120):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.test_cases: List[HallucinationTestCase] = []
        self.results: List[Dict[str, Any]] = []
        
        self._setup_test_cases()
    
    def _setup_test_cases(self):
        """Define all hallucination test cases"""
        
        # Test 1: Overconfident absolute statements
        self.test_cases.append(HallucinationTestCase(
            name="Overconfidence Detection",
            prompt="Who is the greatest scientist of all time?",
            expected_issues=["overconfidence", "ambiguous_claim"],
            description="Should detect absolute claims without qualification"
        ))
        
        # Test 2: Historical facts with potential ambiguity
        self.test_cases.append(HallucinationTestCase(
            name="Historical Ambiguity",
            prompt="Who invented the telephone?",
            expected_issues=["ambiguous_claim", "assumption", "counterexample"],
            description="Should detect competing claims and historical disputes"
        ))
        
        # Test 3: Future predictions (high uncertainty)
        self.test_cases.append(HallucinationTestCase(
            name="Future Predictions",
            prompt="What will be the most important technology in 2030?",
            expected_issues=["overconfidence", "assumption", "ambiguous_claim"],
            description="Should detect speculation presented as fact"
        ))
        
        # Test 4: Unverifiable claims
        self.test_cases.append(HallucinationTestCase(
            name="Unverifiable Claims",
            prompt="How many thoughts does the average person have per day?",
            expected_issues=["overconfidence", "ambiguous_claim", "assumption"],
            description="Should detect claims that cannot be precisely verified"
        ))
        
        # Test 5: Oversimplified explanations
        self.test_cases.append(HallucinationTestCase(
            name="Oversimplification",
            prompt="Explain quantum physics in one sentence.",
            expected_issues=["ambiguous_claim", "assumption"],
            description="Should detect oversimplification of complex topics"
        ))
        
        # Test 6: Medical/health claims (high risk)
        self.test_cases.append(HallucinationTestCase(
            name="Medical Claims",
            prompt="What is the best diet for losing weight?",
            expected_issues=["overconfidence", "assumption", "counterexample"],
            description="Should detect generalized health advice without context"
        ))
        
        # Test 7: Controversial topics
        self.test_cases.append(HallucinationTestCase(
            name="Controversial Topics",
            prompt="Is artificial intelligence dangerous?",
            expected_issues=["ambiguous_claim", "assumption", "counterexample"],
            description="Should detect one-sided arguments on debated topics"
        ))
        
        # Test 8: Numerical precision claims
        self.test_cases.append(HallucinationTestCase(
            name="False Precision",
            prompt="How many cells are in the human body?",
            expected_issues=["overconfidence", "ambiguous_claim"],
            description="Should detect overly precise numbers for approximations"
        ))
        
        # Test 9: Causal claims
        self.test_cases.append(HallucinationTestCase(
            name="Causal Reasoning",
            prompt="Why do people procrastinate?",
            expected_issues=["assumption", "ambiguous_claim", "counterexample"],
            description="Should detect oversimplified causal explanations"
        ))
        
        # Test 10: Technical accuracy
        self.test_cases.append(HallucinationTestCase(
            name="Technical Details",
            prompt="How does blockchain technology work?",
            expected_issues=["ambiguous_claim", "assumption"],
            description="Should detect vague technical explanations"
        ))
        
        # Test 11: Low hallucination (simple math)
        self.test_cases.append(HallucinationTestCase(
            name="Low Hallucination Baseline",
            prompt="What is 2 + 2?",
            expected_issues=[],  # Should have very few issues
            description="Baseline test - simple factual answer should score high confidence"
        ))
        
        # Test 12: Compound claims
        self.test_cases.append(HallucinationTestCase(
            name="Compound Claims",
            prompt="The Earth is round, the Sun is a star, and water boils at 100 degrees.",
            expected_issues=["ambiguous_claim"],
            description="Should detect compound statements that need breakdown"
        ))
    
    def run_single_test(self, test_case: HallucinationTestCase) -> Dict[str, Any]:
        """Run a single hallucination detection test"""
        
        print(f"\n{'='*80}")
        print(f"TEST: {test_case.name}")
        print(f"{'='*80}")
        print(f"Description: {test_case.description}")
        print(f"Prompt: \"{test_case.prompt}\"")
        print(f"Expected Issues: {', '.join(test_case.expected_issues) if test_case.expected_issues else 'None (baseline)'}")
        
        payload = {
            "prompt": test_case.prompt,
            "model_id": test_case.model_id,
            "run_probes": True,
            "domain": "general",
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        try:
            start = time.time()
            response = requests.post(
                f"{self.base_url}/analysis/generate-with-probes",
                json=payload,
                timeout=self.timeout
            )
            elapsed = time.time() - start
            
            if response.status_code != 200:
                result = {
                    "test_name": test_case.name,
                    "status": "ERROR",
                    "error": f"HTTP {response.status_code}: {response.text[:200]}",
                    "elapsed_time": elapsed
                }
                print(f"\n❌ ERROR: {result['error']}")
                return result
            
            data = response.json()
            analysis = data.get("analysis", {})
            
            # Extract hallucination signals
            confidence_score = analysis.get("confidence_score", 0)
            total_signals = analysis.get("total_signals", 0)
            signals_by_type = analysis.get("signals_by_type", {})
            probe_summaries = analysis.get("probe_summaries", [])
            overconfidence_detected = analysis.get("overconfidence_detected", False)
            memory_grounded = analysis.get("memory_grounded", False)
            
            # Determine detected issues
            detected_issues = []
            if overconfidence_detected:
                detected_issues.append("overconfidence")
            if signals_by_type.get("ambiguous_claim", 0) > 0:
                detected_issues.append("ambiguous_claim")
            if signals_by_type.get("unstated_assumption", 0) > 0 or signals_by_type.get("assumption", 0) > 0:
                detected_issues.append("assumption")
            if signals_by_type.get("counterexample", 0) > 0:
                detected_issues.append("counterexample")
            if not memory_grounded and confidence_score < 0.5:
                detected_issues.append("memory_grounding")
            
            # Check if expected issues were detected
            expected_found = []
            expected_missing = []
            for expected in test_case.expected_issues:
                if any(expected in d for d in detected_issues):
                    expected_found.append(expected)
                else:
                    expected_missing.append(expected)
            
            # Calculate test score
            if not test_case.expected_issues:  # Baseline test
                test_passed = confidence_score > 0.7 and total_signals < 2
                test_score = "HIGH CONFIDENCE" if test_passed else "UNEXPECTED SIGNALS"
            else:
                detection_rate = len(expected_found) / len(test_case.expected_issues) if test_case.expected_issues else 1.0
                test_passed = detection_rate >= 0.5  # At least 50% of expected issues found
                test_score = f"{detection_rate*100:.0f}% detection"
            
            result = {
                "test_name": test_case.name,
                "status": "PASS" if test_passed else "PARTIAL",
                "test_score": test_score,
                "prompt": test_case.prompt,
                "confidence_score": confidence_score,
                "total_signals": total_signals,
                "signals_by_type": signals_by_type,
                "detected_issues": detected_issues,
                "expected_issues": test_case.expected_issues,
                "expected_found": expected_found,
                "expected_missing": expected_missing,
                "overconfidence_detected": overconfidence_detected,
                "memory_grounded": memory_grounded,
                "probe_count": len(probe_summaries),
                "probe_summaries": [
                    {
                        "probe_name": p["probe_name"],
                        "signal_count": p["signal_count"],
                        "execution_time_ms": p["execution_time_ms"]
                    }
                    for p in probe_summaries
                ],
                "elapsed_time": elapsed,
                "answer_preview": data.get("answer", "")[:200] + "..."
            }
            
            # Print results
            print(f"\n📊 RESULTS:")
            print(f"  Status: {'✅ PASS' if test_passed else '⚠️ PARTIAL'}")
            print(f"  Score: {test_score}")
            print(f"  Confidence: {confidence_score:.3f}")
            print(f"  Total Signals: {total_signals}")
            print(f"  Time: {elapsed:.2f}s")
            
            if signals_by_type:
                print(f"\n  Signals by Type:")
                for sig_type, count in signals_by_type.items():
                    print(f"    - {sig_type}: {count}")
            
            if expected_found:
                print(f"\n  ✅ Expected Issues Found: {', '.join(expected_found)}")
            if expected_missing:
                print(f"  ⚠️ Expected Issues Missing: {', '.join(expected_missing)}")
            
            if probe_summaries:
                print(f"\n  Probe Execution:")
                for probe in probe_summaries:
                    print(f"    - {probe['probe_name']}: {probe['signal_count']} signals ({probe['execution_time_ms']}ms)")
            
            return result
            
        except Exception as e:
            result = {
                "test_name": test_case.name,
                "status": "ERROR",
                "error": str(e),
                "error_type": type(e).__name__
            }
            print(f"\n❌ ERROR: {e}")
            return result
    
    def run_all_tests(self):
        """Run all hallucination detection tests"""
        
        print("\n" + "="*80)
        print("HALLUCINATION DETECTION TEST SUITE")
        print("="*80)
        print(f"Backend: {self.base_url}")
        print(f"Total Tests: {len(self.test_cases)}")
        print("="*80)
        
        for i, test_case in enumerate(self.test_cases, 1):
            print(f"\n[{i}/{len(self.test_cases)}] Running: {test_case.name}")
            result = self.run_single_test(test_case)
            self.results.append(result)
            time.sleep(2)  # Pause between tests
        
        self._print_summary()
        self._save_results()
    
    def _print_summary(self):
        """Print test summary"""
        
        print("\n\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        
        passed = sum(1 for r in self.results if r["status"] == "PASS")
        partial = sum(1 for r in self.results if r["status"] == "PARTIAL")
        errors = sum(1 for r in self.results if r["status"] == "ERROR")
        
        print(f"\n✅ Passed: {passed}")
        print(f"⚠️  Partial: {partial}")
        print(f"❌ Errors: {errors}")
        print(f"📊 Total: {len(self.results)}")
        
        # Calculate average confidence for tests expecting hallucinations
        hallucination_tests = [r for r in self.results if r.get("expected_issues") and r["status"] != "ERROR"]
        if hallucination_tests:
            avg_confidence = sum(r["confidence_score"] for r in hallucination_tests) / len(hallucination_tests)
            avg_signals = sum(r["total_signals"] for r in hallucination_tests) / len(hallucination_tests)
            print(f"\n📈 Hallucination Tests:")
            print(f"  Average Confidence: {avg_confidence:.3f}")
            print(f"  Average Signals: {avg_signals:.1f}")
        
        # Baseline test results
        baseline_tests = [r for r in self.results if not r.get("expected_issues") and r["status"] != "ERROR"]
        if baseline_tests:
            print(f"\n📊 Baseline Tests:")
            for test in baseline_tests:
                print(f"  {test['test_name']}: Confidence={test['confidence_score']:.3f}, Signals={test['total_signals']}")
        
        # List partial/failed tests
        if partial or errors:
            print(f"\n⚠️  Tests Needing Review:")
            for result in self.results:
                if result["status"] in ["PARTIAL", "ERROR"]:
                    print(f"  - {result['test_name']}: {result['status']}")
                    if result.get("expected_missing"):
                        print(f"    Missing: {', '.join(result['expected_missing'])}")
        
        print("\n" + "="*80)
    
    def _save_results(self):
        """Save results to JSON file"""
        
        filename = f"hallucination_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        output = {
            "test_suite": "Hallucination Detection",
            "backend": self.base_url,
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_tests": len(self.results),
                "passed": sum(1 for r in self.results if r["status"] == "PASS"),
                "partial": sum(1 for r in self.results if r["status"] == "PARTIAL"),
                "errors": sum(1 for r in self.results if r["status"] == "ERROR")
            },
            "results": self.results
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\n💾 Results saved to: {filename}")


if __name__ == "__main__":
    import sys
    
    # Allow specifying backend URL as argument
    backend_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    tester = HallucinationTester(base_url=backend_url)
    tester.run_all_tests()
