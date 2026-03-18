import requests
import json
import os

# Get credentials from environment
account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
api_token = os.getenv("CLOUDFLARE_API_TOKEN")

if not account_id or not api_token:
    print("ERROR: Missing Cloudflare credentials")
    exit(1)

# Test GPT OSS 120B
model = "@cf/openai/gpt-oss-120b"
url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"

headers = {
    "Authorization": f"Bearer {api_token}",
    "Content-Type": "application/json"
}

payload = {
    "messages": [
        {"role": "user", "content": "What is the capital of France?"}
    ],
    "max_tokens": 100,
    "temperature": 0.7
}

print(f"Testing model: {model}")
print(f"URL: {url}")
print("\nSending request...")

response = requests.post(url, json=payload, headers=headers, timeout=30)

print(f"\nStatus: {response.status_code}")
print(f"\nFull Response:")
print(json.dumps(response.json(), indent=2))

if response.status_code == 200:
    data = response.json()
    print(f"\nResponse Keys: {list(data.keys())}")
    if "result" in data:
        print(f"Result Type: {type(data['result'])}")
        print(f"Result Value: {data['result']}")
