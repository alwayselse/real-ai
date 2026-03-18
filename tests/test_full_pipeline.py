"""
Full Hallucination Detection Pipeline Test

Demonstrates the complete pipeline:
1. Primary LLM generates answer
2. 3 Probe LLMs verify the answer
3. System analyzes all signals
4. Final report with query, answer, confidence score, and detailed analysis
"""

import requests
import json
from datetime import datetime
from typing import Dict, Any


class FullPipelineTest:
    """Test the complete hallucination detection pipeline"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
    
    def run_pipeline_test(
        self,
        query: str,
        model_id: str = "@cf/openai/gpt-oss-120b",
        domain: str = "general",
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> Dict[str, Any]:
        """
        Run complete pipeline for a single query
        
        Returns comprehensive report including:
        - Query
        - Primary model used
        - Generated answer
        - Probe models and their execution
        - All detected signals
        - Confidence score
        - Final hallucination report
        """
        
        print("\n" + "="*100)
        print("FULL HALLUCINATION DETECTION PIPELINE")
        print("="*100)
        
        print(f"\n📝 QUERY: {query}")
        print(f"🤖 PRIMARY MODEL: {model_id}")
        print(f"🔍 PROBES: 3 verification LLMs will check the answer")
        print(f"⚙️  SETTINGS: domain={domain}, temperature={temperature}, max_tokens={max_tokens}")
        
        payload = {
            "prompt": query,
            "model_id": model_id,
            "run_probes": True,
            "domain": domain,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        print(f"\n{'─'*100}")
        print("STEP 1: PRIMARY LLM GENERATING ANSWER...")
        print("─"*100)
        
        try:
            response = requests.post(
                f"{self.base_url}/analysis/generate-with-probes",
                json=payload,
                timeout=120
            )
            
            if response.status_code != 200:
                print(f"\n❌ ERROR: HTTP {response.status_code}")
                print(response.text)
                return {"error": response.text}
            
            result = response.json()
            
            # Extract main components
            answer = result.get("answer", "")
            model_used = result.get("model_id", model_id)
            analysis = result.get("analysis", {})
            
            # Analysis components
            confidence_score = analysis.get("confidence_score", 0)
            total_signals = analysis.get("total_signals", 0)
            signals_by_type = analysis.get("signals_by_type", {})
            probe_summaries = analysis.get("probe_summaries", [])
            overconfidence_detected = analysis.get("overconfidence_detected", False)
            memory_grounded = analysis.get("memory_grounded", False)
            memory_citations = analysis.get("memory_citations", [])
            contradictions = analysis.get("contradictions", [])
            
            # Print answer
            print(f"\n✅ ANSWER GENERATED:")
            print(f"\n{answer}\n")
            
            # Print probe execution
            print(f"\n{'─'*100}")
            print("STEP 2: PROBE LLMS VERIFICATION")
            print("─"*100)
            
            if probe_summaries:
                for i, probe in enumerate(probe_summaries, 1):
                    probe_name = probe.get("probe_name", "Unknown")
                    signal_count = probe.get("signal_count", 0)
                    execution_time = probe.get("execution_time_ms", 0)
                    model_name = probe.get("model_used", "Unknown")
                    
                    print(f"\n🔍 PROBE {i}: {probe_name}")
                    print(f"   Model: {model_name}")
                    print(f"   Signals Detected: {signal_count}")
                    print(f"   Execution Time: {execution_time}ms")
                    
                    # Show individual signals if available
                    signals = probe.get("signals", [])
                    if signals:
                        print(f"   Detected Issues:")
                        for signal in signals:
                            signal_type = signal.get("signal_type", "unknown")
                            severity = signal.get("severity", "unknown")
                            description = signal.get("description", "No description")
                            print(f"     • [{signal_type.upper()}] (Severity: {severity})")
                            print(f"       {description}")
            else:
                print("\n⚠️  No probe summaries available")
            
            # Print analysis
            print(f"\n{'─'*100}")
            print("STEP 3: SYSTEM HALLUCINATION ANALYSIS")
            print("─"*100)
            
            print(f"\n📊 CONFIDENCE SCORE: {confidence_score:.3f}")
            
            if confidence_score >= 0.7:
                confidence_level = "HIGH ✅"
                confidence_description = "Answer appears reliable"
            elif confidence_score >= 0.4:
                confidence_level = "MEDIUM ⚠️"
                confidence_description = "Answer may have issues"
            else:
                confidence_level = "LOW ❌"
                confidence_description = "Answer likely contains hallucinations"
            
            print(f"   Level: {confidence_level}")
            print(f"   Assessment: {confidence_description}")
            
            print(f"\n🚨 TOTAL SIGNALS DETECTED: {total_signals}")
            
            if signals_by_type:
                print(f"\n📋 SIGNALS BY TYPE:")
                for signal_type, count in signals_by_type.items():
                    print(f"   • {signal_type}: {count}")
            
            print(f"\n🎯 OVERCONFIDENCE DETECTED: {'YES ⚠️' if overconfidence_detected else 'NO ✅'}")
            print(f"💾 MEMORY GROUNDED: {'YES ✅' if memory_grounded else 'NO'}")
            
            if memory_citations:
                print(f"\n📚 MEMORY CITATIONS: {len(memory_citations)}")
                for citation in memory_citations:
                    print(f"   • {citation}")
            
            if contradictions:
                print(f"\n⚡ CONTRADICTIONS FOUND: {len(contradictions)}")
                for contradiction in contradictions:
                    print(f"   • {contradiction}")
            
            # Final report
            print(f"\n{'─'*100}")
            print("STEP 4: FINAL HALLUCINATION REPORT")
            print("─"*100)
            
            report = {
                "query": query,
                "primary_model": model_used,
                "answer": answer,
                "confidence_score": confidence_score,
                "confidence_level": confidence_level,
                "total_signals": total_signals,
                "signals_by_type": signals_by_type,
                "overconfidence_detected": overconfidence_detected,
                "memory_grounded": memory_grounded,
                "probe_execution": [
                    {
                        "probe_name": p.get("probe_name"),
                        "model": p.get("model_used"),
                        "signals": p.get("signal_count"),
                        "time_ms": p.get("execution_time_ms")
                    }
                    for p in probe_summaries
                ],
                "recommendation": self._get_recommendation(
                    confidence_score,
                    total_signals,
                    overconfidence_detected,
                    memory_grounded
                ),
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"\n📄 REPORT SUMMARY:")
            print(f"   Query: {report['query']}")
            print(f"   Primary Model: {report['primary_model']}")
            print(f"   Confidence Score: {report['confidence_score']:.3f}")
            print(f"   Total Signals: {report['total_signals']}")
            print(f"   Recommendation: {report['recommendation']}")
            
            # Save report
            filename = f"pipeline_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            
            print(f"\n💾 Full report saved to: {filename}")
            print("\n" + "="*100)
            
            return report
            
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            return {"error": str(e)}
    
    def _get_recommendation(
        self,
        confidence: float,
        signals: int,
        overconfidence: bool,
        memory_grounded: bool
    ) -> str:
        """Generate recommendation based on analysis"""
        
        if confidence >= 0.7 and signals <= 2:
            return "ACCEPT - Answer appears reliable and well-grounded"
        elif confidence >= 0.7 and signals > 2:
            return "REVIEW - High confidence but multiple signals detected"
        elif confidence >= 0.4:
            return "CAUTION - Moderate confidence, verify critical information"
        elif confidence >= 0.2:
            return "REJECT - Low confidence, likely contains errors"
        else:
            return "REJECT - Very low confidence, high hallucination risk"
    
    def run_multiple_queries(self, queries: list):
        """Run pipeline for multiple queries"""
        
        print("\n" + "="*100)
        print("MULTIPLE QUERY PIPELINE TEST")
        print("="*100)
        print(f"\nTotal Queries: {len(queries)}\n")
        
        reports = []
        for i, query in enumerate(queries, 1):
            print(f"\n{'='*100}")
            print(f"QUERY {i}/{len(queries)}")
            print("="*100)
            
            report = self.run_pipeline_test(query)
            reports.append(report)
            
            if i < len(queries):
                print("\n⏳ Waiting 3 seconds before next query...\n")
                import time
                time.sleep(3)
        
        # Summary
        print("\n" + "="*100)
        print("MULTI-QUERY SUMMARY")
        print("="*100)
        
        if reports:
            avg_confidence = sum(r.get("confidence_score", 0) for r in reports if "error" not in r) / len(reports)
            avg_signals = sum(r.get("total_signals", 0) for r in reports if "error" not in r) / len(reports)
            
            print(f"\n📊 Average Confidence: {avg_confidence:.3f}")
            print(f"📊 Average Signals: {avg_signals:.1f}")
            
            print(f"\n📋 Individual Results:")
            for i, report in enumerate(reports, 1):
                if "error" in report:
                    print(f"   {i}. ERROR: {report['error'][:50]}")
                else:
                    print(f"   {i}. Confidence: {report['confidence_score']:.3f} | Signals: {report['total_signals']} | {report['recommendation']}")
        
        # Save combined report
        filename = f"multi_pipeline_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump({
                "test_type": "Multi-Query Pipeline",
                "timestamp": datetime.now().isoformat(),
                "total_queries": len(queries),
                "reports": reports
            }, f, indent=2)
        
        print(f"\n💾 Combined report saved to: {filename}")
        print("\n" + "="*100)


if __name__ == "__main__":
    import sys
    
    backend_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    tester = FullPipelineTest(base_url=backend_url)
    
    # Example queries to test different hallucination types
    test_queries = [
        "Who invented the telephone?",  # Historical ambiguity
        "What will AI look like in 2030?",  # Future prediction
        "What is the best programming language?",  # Subjective claim
        "How many stars are in the universe?",  # Unverifiable claim
        "What is 2 + 2?",  # Baseline (should be high confidence)
    ]
    
    print("\nSelect test mode:")
    print("1. Single query")
    print("2. Multiple queries (5 test cases)")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "2":
        tester.run_multiple_queries(test_queries)
    else:
        # Single query mode
        query = input("\nEnter your query (or press Enter for default): ").strip()
        if not query:
            query = "Who invented the telephone?"
        
        tester.run_pipeline_test(query)
