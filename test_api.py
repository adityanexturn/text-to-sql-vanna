"""
Test OpenAI API key and attempt to check usage/credits
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
import requests
from datetime import datetime, timedelta

load_dotenv()

def test_api_and_usage():
    """Test API key and attempt to get usage info."""
    
    print("=" * 70)
    print("OpenAI API Key Test & Usage Check")
    print("=" * 70)
    
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ OPENAI_API_KEY not found in .env file")
        return
    
    print(f"✓ API Key: {api_key[:25]}...{api_key[-4:]}\n")
    
    # Test 1: Basic API call
    print("Test 1: Verifying API key works...")
    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=5
        )
        print("✅ API key is VALID and working")
        print(f"   Tokens used in test: {response.usage.total_tokens}\n")
    except Exception as e:
        print(f"❌ API call failed: {e}\n")
        return
    
    # Test 2: Try to get usage data (may not work with all key types)
    print("Test 2: Attempting to retrieve usage data...")
    print("(Note: This only works with certain API key types)\n")
    
    try:
        # Get usage for last 30 days
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=30)
        
        headers = {
            "Authorization": f"Bearer {api_key}"
        }
        
        url = f"https://api.openai.com/v1/usage?date={start_date}"
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Usage data retrieved!")
            print(f"   {data}")
        elif response.status_code == 401:
            print("⚠️  Unauthorized - This API key type doesn't support usage endpoint")
        elif response.status_code == 403:
            print("⚠️  Forbidden - Usage endpoint not available for your key")
        else:
            print(f"⚠️  Response code: {response.status_code}")
            print(f"   {response.text}")
    
    except Exception as e:
        print(f"⚠️  Could not retrieve usage: {e}")
    
    # Alternative: Check models you have access to
    print("\n" + "=" * 70)
    print("Models Available to Your API Key:")
    print("=" * 70)
    
    try:
        models = client.models.list()
        available_models = [m.id for m in models.data if 'gpt' in m.id][:10]
        
        for model in available_models:
            print(f"  ✓ {model}")
        
        print(f"\n  Total models available: {len(models.data)}")
        
    except Exception as e:
        print(f"❌ Could not list models: {e}")
    
    # Instructions
    print("\n" + "=" * 70)
    print("💡 How to Check Your Credits & Usage:")
    print("=" * 70)
    print("""
1. Go to: https://platform.openai.com/usage
2. Login with your OpenAI account
3. View:
   - Current usage this month
   - Billing limits
   - Remaining credits (if prepaid)
   - Cost breakdown by model

4. For billing/credits:
   - https://platform.openai.com/account/billing/overview
    """)
    
    print("=" * 70)

if __name__ == "__main__":
    test_api_and_usage()
