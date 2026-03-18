"""
Test script for cost analytics endpoints.
"""
import asyncio
import httpx


BASE_URL = "http://localhost:8000"


async def test_cost_endpoints():
    """Test all cost analytics endpoints."""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("="*60)
        print("🧪 Testing Cost Analytics Endpoints")
        print("="*60)
        
        # Test 1: Model Pricing
        print("\n[1/4] Testing GET /cost/pricing...")
        try:
            response = await client.get(f"{BASE_URL}/cost/pricing")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Status: {response.status_code}")
                print(f"📊 Found {len(data)} models with pricing")
                for model in data[:3]:  # Show first 3
                    print(f"   - {model['model_id']}: {model['pricing_type']}")
            else:
                print(f"❌ Failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        # Test 2: Cost Summary
        print("\n[2/4] Testing GET /cost/summary...")
        try:
            response = await client.get(f"{BASE_URL}/cost/summary?window=30d")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Status: {response.status_code}")
                print(f"💰 Total Cost: ${data['total_cost_usd']:.4f}")
                print(f"📊 Total Requests: {data['total_requests']}")
                print(f"🎯 Total Tokens: {data['total_tokens']:,}")
                print(f"📈 Avg Cost/Request: ${data['avg_cost_per_request']:.6f}")
                print(f"\n   Models ({len(data['by_model'])}):")
                for model in data['by_model'][:3]:
                    print(f"   - {model['identifier']}: ${model['total_cost_usd']:.4f}")
            else:
                print(f"❌ Failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        # Test 3: Cost Trends
        print("\n[3/4] Testing GET /cost/trends...")
        try:
            response = await client.get(f"{BASE_URL}/cost/trends?window=7d")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Status: {response.status_code}")
                print(f"📅 Daily costs: {len(data['daily_costs'])} days")
                if data['daily_costs']:
                    print(f"\n   Recent days:")
                    for day in data['daily_costs'][-3:]:
                        print(f"   - {day['date']}: ${day['cost_usd']:.4f} ({day['requests']} req)")
            else:
                print(f"❌ Failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        # Test 4: Cost Forecast
        print("\n[4/4] Testing GET /cost/forecast...")
        try:
            response = await client.get(
                f"{BASE_URL}/cost/forecast?forecast_days=7&historical_days=14"
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Status: {response.status_code}")
                print(f"🔮 Forecast Days: {data['forecast_days']}")
                print(f"📊 Historical Days: {data['historical_days']}")
                print(f"💰 Predicted Monthly: ${data['predicted_monthly_cost']:.2f}")
                print(f"📈 Predicted Annual: ${data['predicted_annual_cost']:.2f}")
                print(f"📊 Trend: {data['trend']}")
                if data['growth_rate_percent']:
                    print(f"📈 Growth Rate: {data['growth_rate_percent']:.1f}%")
                print(f"💵 Avg Daily Cost: ${data['avg_daily_cost']:.4f}")
            else:
                print(f"❌ Failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("\n" + "="*60)
        print("✅ Cost Analytics Testing Complete!")
        print("="*60)


async def test_generation_with_tokens():
    """Test that token tracking works in generation."""
    
    print("\n" + "="*60)
    print("🧪 Testing Token Tracking in Generation")
    print("="*60)
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        payload = {
            "prompt": "Explain what a neural network is in 2 sentences.",
            "model_id": "gemini-3-flash-preview",
            "run_probes": False,
            "temperature": 0.3,
            "max_tokens": 100
        }
        
        print("\n[Generating text...]")
        try:
            response = await client.post(
                f"{BASE_URL}/analysis/generate-with-probes",
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Generation successful!")
                print(f"📝 Answer: {data['answer'][:100]}...")
                print(f"🎯 Request ID: {data['request_id']}")
                
                # Wait a moment for DB commit
                await asyncio.sleep(2)
                
                # Check if cost was recorded
                print("\n[Checking conversation log...]")
                conv_response = await client.get(
                    f"{BASE_URL}/analytics/conversations/{data['request_id']}"
                )
                
                if conv_response.status_code == 200:
                    conv_data = conv_response.json()
                    conv = conv_data.get('conversation', {})
                    
                    # These fields might not be in the response schema yet
                    print(f"✅ Conversation logged")
                    print(f"   Model: {conv.get('model_id')}")
                    print(f"   Execution: {conv.get('execution_time_ms')}ms")
                    
                    # Check summary for token data
                    summary_response = await client.get(f"{BASE_URL}/cost/summary?window=1d")
                    if summary_response.status_code == 200:
                        summary = summary_response.json()
                        print(f"\n✅ Recent cost summary:")
                        print(f"   Total cost: ${summary['total_cost_usd']:.6f}")
                        print(f"   Total tokens: {summary['total_tokens']:,}")
                        print(f"   Requests: {summary['total_requests']}")
                else:
                    print(f"⚠️  Could not fetch conversation details")
            else:
                print(f"❌ Generation failed: {response.status_code}")
                print(f"   {response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "="*60)
    print("✅ Token Tracking Test Complete!")
    print("="*60)


if __name__ == "__main__":
    print("\n🚀 Starting Cost Analytics Tests\n")
    
    # Test cost endpoints
    asyncio.run(test_cost_endpoints())
    
    # Test token tracking in generation
    asyncio.run(test_generation_with_tokens())
    
    print("\n✨ All tests completed!\n")
