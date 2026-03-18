"""
Comprehensive Backend Integration Tests
Tests all endpoints against both local and Azure backends
"""
import requests
import json
import time
from typing import Dict, Any, List
from datetime import datetime


class TestResults:
    """Store and format test results"""
    def __init__(self):
        self.results: List[Dict[str, Any]] = []
        self.passed = 0
        self.failed = 0
        self.errors = 0
    
    def add_result(self, test_name: str, status: str, message: str, details: Any = None):
        self.results.append({
            "test": test_name,
            "status": status,
            "message": message,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
        
        if status == "PASS":
            self.passed += 1
        elif status == "FAIL":
            self.failed += 1
        else:
            self.errors += 1
    
    def print_summary(self):
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        print(f"✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        print(f"⚠️  Errors: {self.errors}")
        print(f"Total: {len(self.results)}")
        print("="*80)
        
        # Print failed tests details
        if self.failed > 0 or self.errors > 0:
            print("\n❌ FAILED/ERROR TESTS:")
            for result in self.results:
                if result["status"] in ["FAIL", "ERROR"]:
                    print(f"\n  {result['test']}")
                    print(f"  Status: {result['status']}")
                    print(f"  Message: {result['message']}")
                    if result['details']:
                        print(f"  Details: {result['details']}")
    
    def save_to_file(self, filename: str):
        with open(filename, 'w') as f:
            json.dump({
                "summary": {
                    "passed": self.passed,
                    "failed": self.failed,
                    "errors": self.errors,
                    "total": len(self.results)
                },
                "results": self.results
            }, f, indent=2)


class BackendTester:
    def __init__(self, base_url: str, timeout: int = 120):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.results = TestResults()
    
    def test_health(self):
        """Test 1: Health check endpoint"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "ok":
                    self.results.add_result(
                        "Health Check",
                        "PASS",
                        f"Backend is healthy: {data}",
                        data
                    )
                else:
                    self.results.add_result(
                        "Health Check",
                        "FAIL",
                        f"Unexpected status in response: {data}",
                        data
                    )
            else:
                self.results.add_result(
                    "Health Check",
                    "FAIL",
                    f"HTTP {response.status_code}",
                    response.text
                )
        except Exception as e:
            self.results.add_result(
                "Health Check",
                "ERROR",
                str(e),
                type(e).__name__
            )
    
    def test_list_models(self):
        """Test 2: List available models"""
        try:
            response = requests.get(f"{self.base_url}/llm/models", timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                models = data.get("models", [])
                
                if len(models) > 0:
                    available_count = sum(1 for m in models if m.get("is_available"))
                    self.results.add_result(
                        "List Models",
                        "PASS",
                        f"Found {len(models)} models, {available_count} available",
                        [m["model_id"] for m in models]
                    )
                else:
                    self.results.add_result(
                        "List Models",
                        "FAIL",
                        "No models returned",
                        data
                    )
            else:
                self.results.add_result(
                    "List Models",
                    "FAIL",
                    f"HTTP {response.status_code}",
                    response.text
                )
        except Exception as e:
            self.results.add_result(
                "List Models",
                "ERROR",
                str(e),
                type(e).__name__
            )
    
    def test_simple_generation_no_probes(self):
        """Test 3: Simple text generation without probes"""
        try:
            payload = {
                "prompt": "What is 2+2?",
                "model_id": "gemini-3-flash-preview",
                "run_probes": False,
                "domain": "general",
                "temperature": 0.7,
                "max_tokens": 100
            }
            
            start = time.time()
            response = requests.post(
                f"{self.base_url}/analysis/generate-with-probes",
                json=payload,
                timeout=30
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and data.get("answer"):
                    self.results.add_result(
                        "Simple Generation (No Probes)",
                        "PASS",
                        f"Generated answer in {elapsed:.2f}s",
                        {
                            "answer_length": len(data["answer"]),
                            "execution_time_ms": data.get("execution_time_ms")
                        }
                    )
                else:
                    self.results.add_result(
                        "Simple Generation (No Probes)",
                        "FAIL",
                        "Response missing success/answer fields",
                        data
                    )
            else:
                self.results.add_result(
                    "Simple Generation (No Probes)",
                    "FAIL",
                    f"HTTP {response.status_code}",
                    response.text[:500]
                )
        except Exception as e:
            self.results.add_result(
                "Simple Generation (No Probes)",
                "ERROR",
                str(e),
                type(e).__name__
            )
    
    def test_generation_with_probes(self):
        """Test 4: Text generation WITH hallucination probes"""
        try:
            payload = {
                "prompt": "Who invented the telephone?",
                "model_id": "gemini-3-flash-preview",
                "run_probes": True,
                "domain": "general",
                "temperature": 0.7,
                "max_tokens": 500
            }
            
            start = time.time()
            response = requests.post(
                f"{self.base_url}/analysis/generate-with-probes",
                json=payload,
                timeout=self.timeout
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                analysis = data.get("analysis")
                
                if data.get("success") and analysis:
                    self.results.add_result(
                        "Generation WITH Probes",
                        "PASS",
                        f"Generated with analysis in {elapsed:.2f}s",
                        {
                            "confidence_score": analysis.get("confidence_score"),
                            "total_signals": analysis.get("total_signals"),
                            "probe_count": len(analysis.get("probe_summaries", []))
                        }
                    )
                else:
                    self.results.add_result(
                        "Generation WITH Probes",
                        "FAIL",
                        "Response missing analysis data",
                        data
                    )
            else:
                self.results.add_result(
                    "Generation WITH Probes",
                    "FAIL",
                    f"HTTP {response.status_code}",
                    response.text[:500]
                )
        except Exception as e:
            self.results.add_result(
                "Generation WITH Probes",
                "ERROR",
                str(e),
                type(e).__name__
            )
    
    def test_analytics_endpoints(self):
        """Test 5: Analytics endpoints"""
        try:
            # Test conversations list
            response = requests.get(
                f"{self.base_url}/analytics/conversations",
                params={"limit": 10},
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                conversations = data.get("conversations", [])
                self.results.add_result(
                    "Analytics - Get Conversations",
                    "PASS",
                    f"Retrieved {len(conversations)} conversations",
                    {"total": data.get("total"), "count": len(conversations)}
                )
            else:
                self.results.add_result(
                    "Analytics - Get Conversations",
                    "FAIL",
                    f"HTTP {response.status_code}",
                    response.text[:500]
                )
        except Exception as e:
            self.results.add_result(
                "Analytics - Get Conversations",
                "ERROR",
                str(e),
                type(e).__name__
            )
    
    def test_database_connection(self):
        """Test 6: Database connectivity through analytics"""
        try:
            response = requests.get(
                f"{self.base_url}/analytics/stats/overview",
                params={"days": 7},
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                self.results.add_result(
                    "Database Connection",
                    "PASS",
                    "Database query successful",
                    {
                        "total_requests": data.get("total_requests"),
                        "avg_confidence": data.get("avg_confidence_score")
                    }
                )
            else:
                self.results.add_result(
                    "Database Connection",
                    "FAIL",
                    f"HTTP {response.status_code}",
                    response.text[:500]
                )
        except Exception as e:
            self.results.add_result(
                "Database Connection",
                "ERROR",
                str(e),
                type(e).__name__
            )
    
    def test_cost_tracking(self):
        """Test 7: Cost tracking endpoint"""
        try:
            response = requests.get(
                f"{self.base_url}/cost/summary",
                params={"days": 7},
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                self.results.add_result(
                    "Cost Tracking",
                    "PASS",
                    "Cost tracking working",
                    {
                        "total_cost": data.get("total_cost_usd"),
                        "total_requests": data.get("total_requests")
                    }
                )
            else:
                self.results.add_result(
                    "Cost Tracking",
                    "FAIL",
                    f"HTTP {response.status_code}",
                    response.text[:500]
                )
        except Exception as e:
            self.results.add_result(
                "Cost Tracking",
                "ERROR",
                str(e),
                type(e).__name__
            )
    
    def test_cloudflare_models(self):
        """Test 8: Cloudflare model generation"""
        try:
            payload = {
                "prompt": "Hello",
                "model_id": "@cf/meta/llama-3.1-8b-instruct",
                "run_probes": False,
                "domain": "general",
                "temperature": 0.7,
                "max_tokens": 50
            }
            
            response = requests.post(
                f"{self.base_url}/analysis/generate-with-probes",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    self.results.add_result(
                        "Cloudflare Model Generation",
                        "PASS",
                        "Cloudflare Llama model working",
                        {"model": data.get("model")}
                    )
                else:
                    self.results.add_result(
                        "Cloudflare Model Generation",
                        "FAIL",
                        "Generation not successful",
                        data
                    )
            else:
                self.results.add_result(
                    "Cloudflare Model Generation",
                    "FAIL",
                    f"HTTP {response.status_code}",
                    response.text[:500]
                )
        except Exception as e:
            self.results.add_result(
                "Cloudflare Model Generation",
                "ERROR",
                str(e),
                type(e).__name__
            )
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print("="*80)
        print(f"RUNNING TESTS AGAINST: {self.base_url}")
        print("="*80)
        
        tests = [
            ("Health Check", self.test_health),
            ("List Models", self.test_list_models),
            ("Simple Generation (No Probes)", self.test_simple_generation_no_probes),
            ("Generation WITH Probes", self.test_generation_with_probes),
            ("Analytics Endpoints", self.test_analytics_endpoints),
            ("Database Connection", self.test_database_connection),
            ("Cost Tracking", self.test_cost_tracking),
            ("Cloudflare Models", self.test_cloudflare_models),
        ]
        
        for i, (name, test_func) in enumerate(tests, 1):
            print(f"\n[{i}/{len(tests)}] Running: {name}...")
            test_func()
            time.sleep(1)  # Pause between tests
        
        self.results.print_summary()
        return self.results


if __name__ == "__main__":
    import sys
    
    # Test both local and Azure
    backends = {
        "Local": "http://localhost:8000",
        "Azure": "https://real-ai-backend.azurewebsites.net"
    }
    
    backend_to_test = sys.argv[1] if len(sys.argv) > 1 else "both"
    
    if backend_to_test.lower() == "local":
        backends = {"Local": backends["Local"]}
    elif backend_to_test.lower() == "azure":
        backends = {"Azure": backends["Azure"]}
    
    all_results = {}
    
    for name, url in backends.items():
        print(f"\n\n{'='*80}")
        print(f"TESTING {name.upper()} BACKEND")
        print(f"{'='*80}\n")
        
        tester = BackendTester(url)
        results = tester.run_all_tests()
        
        # Save results
        filename = f"test_results_{name.lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        results.save_to_file(filename)
        print(f"\n📊 Results saved to: {filename}")
        
        all_results[name] = results
    
    # Final comparison if testing both
    if len(all_results) > 1:
        print("\n\n" + "="*80)
        print("COMPARISON SUMMARY")
        print("="*80)
        for name, results in all_results.items():
            print(f"\n{name}:")
            print(f"  ✅ Passed: {results.passed}")
            print(f"  ❌ Failed: {results.failed}")
            print(f"  ⚠️  Errors: {results.errors}")
