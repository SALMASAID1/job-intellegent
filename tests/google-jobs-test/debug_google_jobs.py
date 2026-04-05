"""
Debug test for Google Jobs API - check raw response
"""
import os
import json
from pathlib import Path

try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass

from serpapi import GoogleSearch

# Get API key
api_key = os.getenv('SERPAPI_API_KEY')

if not api_key:
    print("❌ ERROR: SERPAPI_API_KEY not found in environment variables")
    print("   Please set it in your .env file")
    exit(1)

print(f"🔑 API Key (first 10 chars): {api_key[:10]}...")
print(f"🔍 Testing Google Jobs API\n")

# Test different queries
test_queries = [
    {"q": "Python developer", "location": "Paris, France"},
    {"q": "Data Engineer", "location": "Paris, Île-de-France, France"},
    {"q": "Software Engineer", "location": "France"},
]

for i, test_params in enumerate(test_queries, 1):
    print(f"\n{'='*80}")
    print(f"TEST {i}: Query='{test_params['q']}' | Location='{test_params['location']}'")
    print(f"{'='*80}")

    params = {
        "engine": "google_jobs",
        "q": test_params["q"],
        "location": test_params["location"],
        "hl": "fr",
        "gl": "fr",
        "api_key": api_key
    }

    try:
        search = GoogleSearch(params)
        results = search.get_dict()

        # Check what we got
        jobs = results.get("jobs_results", [])
        print(f"✓ API Response received")
        print(f"  - Total jobs found: {len(jobs)}")

        if len(jobs) > 0:
            print(f"\n📋 First 3 jobs:")
            for idx, job in enumerate(jobs[:3], 1):
                print(f"\n  {idx}. {job.get('title', 'N/A')}")
                print(f"     Company: {job.get('company_name', 'N/A')}")
                print(f"     Location: {job.get('location', 'N/A')}")
                print(f"     Via: {job.get('via', 'N/A')}")

            # Save raw response for inspection
            output_file = f"raw_response_test_{i}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"\n  ✓ Full raw response saved to: {output_file}")

            # SUCCESS - we can stop here
            print(f"\n{'🎉'*20}")
            print(f"SUCCESS! Found {len(jobs)} jobs with this query!")
            print(f"{'🎉'*20}")
            break
        else:
            print(f"  ⚠ No jobs found with this query")
            # Save response to debug why
            with open(f"empty_response_test_{i}.json", 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"  - Saved empty response for debugging")

    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()

print(f"\n{'='*80}")
print(f"Debug test completed!")
print(f"{'='*80}")
