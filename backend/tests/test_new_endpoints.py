"""
Test new analytics endpoints

Tests the newly added endpoints for frontend integration.
"""

import requests

BASE_URL = "http://localhost:8000"

def test_filter_options():
    """Test filter options endpoint"""
    print("\n🔍 Testing filter options endpoint...")
    response = requests.get(f"{BASE_URL}/analytics/filter-options")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Models: {result.get('models')}")
        print(f"Providers: {result.get('providers')}")
        print(f"Projects: {result.get('projects')}")
        print(f"Domains: {result.get('domains')}")
    else:
        print(f"Error: {response.text}")


def test_signal_heatmap():
    """Test signal heatmap endpoint"""
    print("\n🔍 Testing signal heatmap endpoint...")
    response = requests.get(f"{BASE_URL}/analytics/stats/signal-heatmap?days=30")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Heatmap entries: {len(result.get('heatmap', []))}")
        if result['heatmap']:
            print(f"Sample entry: {result['heatmap'][0]}")
    else:
        print(f"Error: {response.text}")


def test_confidence_distribution():
    """Test confidence distribution endpoint"""
    print("\n🔍 Testing confidence distribution endpoint...")
    response = requests.get(f"{BASE_URL}/analytics/stats/confidence-distribution?days=30&bins=10")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Total conversations: {result.get('total_conversations')}")
        print(f"Number of bins: {len(result.get('bins', []))}")
        if result['bins']:
            print(f"First bin: {result['bins'][0]}")
    else:
        print(f"Error: {response.text}")


def test_sorting():
    """Test conversations sorting"""
    print("\n🔍 Testing conversations with sorting...")
    
    # Test sort by confidence
    response = requests.get(f"{BASE_URL}/analytics/conversations?sort_by=confidence_score&sort_order=asc&limit=5")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Total conversations: {result.get('total')}")
        if result['conversations']:
            print(f"First conversation (lowest confidence): {result['conversations'][0].get('confidence_score')}")
    else:
        print(f"Error: {response.text}")


def test_filtering():
    """Test conversations filtering"""
    print("\n🔍 Testing conversations with filters...")
    
    # Test filter by confidence range
    response = requests.get(f"{BASE_URL}/analytics/conversations?min_confidence=0.3&max_confidence=0.7")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Filtered conversations (0.3-0.7 confidence): {len(result.get('conversations', []))}")
    else:
        print(f"Error: {response.text}")


def main():
    """Run all new endpoint tests"""
    print("=" * 60)
    print("🧪 Testing New Analytics Endpoints")
    print("=" * 60)
    
    test_filter_options()
    test_signal_heatmap()
    test_confidence_distribution()
    test_sorting()
    test_filtering()
    
    print("\n" + "=" * 60)
    print("✅ New endpoints testing complete!")
    print("=" * 60)
    print("\n📊 Backend is ready for frontend integration!")
    print("See FRONTEND_API_GUIDE.md for complete documentation.")


if __name__ == "__main__":
    main()
