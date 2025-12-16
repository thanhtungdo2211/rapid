#!/usr/bin/env python3
"""
Test script to verify RAPID API endpoints.

Run this after starting the API server to test all endpoints.
"""

import json
import sys
from pathlib import Path

import requests

# API base URL
BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api/v1"


def print_section(title: str):
    """Print a section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_health():
    """Test health endpoint."""
    print_section("Testing Health Endpoint")
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_create_concept():
    """Test concept creation."""
    print_section("Testing Concept Creation")
    
    data = {
        "name": "test_coffee_mug",
        "text_prompt": "A ceramic coffee mug for testing"
    }
    
    response = requests.post(f"{API_URL}/concepts", json=data)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 201:
        concept = response.json()
        print(f"Response: {json.dumps(concept, indent=2)}")
        return concept["id"]
    elif response.status_code == 503:
        print("⚠️  Service not ready - concept store not initialized")
        print(f"Response: {response.json()}")
        return None
    else:
        print(f"❌ Failed: {response.json()}")
        return None


def test_list_concepts():
    """Test listing concepts."""
    print_section("Testing List Concepts")
    
    response = requests.get(f"{API_URL}/concepts")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Concepts: {data['total']}")
        print(f"Response: {json.dumps(data, indent=2)}")
        return True
    elif response.status_code == 503:
        print("⚠️  Service not ready")
        return False
    else:
        print(f"❌ Failed: {response.json()}")
        return False


def test_get_concept(concept_id: str):
    """Test getting a specific concept."""
    print_section(f"Testing Get Concept: {concept_id}")
    
    response = requests.get(f"{API_URL}/concepts/{concept_id}")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return True
    elif response.status_code == 404:
        print(f"⚠️  Concept not found: {concept_id}")
        return False
    else:
        print(f"❌ Failed: {response.json()}")
        return False


def test_add_example(concept_id: str):
    """Test adding an example to a concept."""
    print_section(f"Testing Add Example to: {concept_id}")
    
    # Create a dummy embedding (512-dim)
    dummy_embedding = [0.1] * 512
    
    response = requests.post(
        f"{API_URL}/concepts/{concept_id}/positive",
        json=dummy_embedding
    )
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 201:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return True
    else:
        print(f"❌ Failed: {response.json()}")
        return False


def test_delete_concept(concept_id: str):
    """Test deleting a concept."""
    print_section(f"Testing Delete Concept: {concept_id}")
    
    response = requests.delete(f"{API_URL}/concepts/{concept_id}")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 204:
        print("✅ Concept deleted successfully")
        return True
    else:
        print(f"❌ Failed: {response.json()}")
        return False


def test_embed_no_image():
    """Test embedding endpoint (will fail without image)."""
    print_section("Testing Embed Endpoint (No Image)")
    
    # This will fail with 422 or 503, which is expected
    print("Note: This test will fail as expected (no image provided)")
    print("In real usage, upload an actual image file.")
    
    response = requests.post(f"{API_URL}/embed")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # 422 (validation error) or 503 (service not ready) are both OK
    return response.status_code in [422, 503]


def test_detect_no_image():
    """Test detection endpoint (will fail without image)."""
    print_section("Testing Detect Endpoint (No Image)")
    
    print("Note: This test will fail as expected (no image provided)")
    print("In real usage, upload an actual image file.")
    
    response = requests.post(f"{API_URL}/detect")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # 422 (validation error) or 503 (service not ready) are both OK
    return response.status_code in [422, 503]


def main():
    """Run all tests."""
    print(f"\n{'#'*60}")
    print(f"#  RAPID API Test Suite")
    print(f"#  Testing: {BASE_URL}")
    print(f"#{'#'*60}")
    
    results = {}
    
    # Test 1: Health check
    results["health"] = test_health()
    
    # Test 2: List concepts (empty initially)
    results["list_concepts"] = test_list_concepts()
    
    # Test 3: Create concept
    concept_id = test_create_concept()
    results["create_concept"] = concept_id is not None
    
    if concept_id:
        # Test 4: Get concept
        results["get_concept"] = test_get_concept(concept_id)
        
        # Test 5: Add example
        results["add_example"] = test_add_example(concept_id)
        
        # Test 6: List concepts again (should have 1)
        results["list_concepts_2"] = test_list_concepts()
        
        # Test 7: Delete concept
        results["delete_concept"] = test_delete_concept(concept_id)
    
    # Test 8: Embed endpoint (expected to fail gracefully)
    results["embed_no_image"] = test_embed_no_image()
    
    # Test 9: Detect endpoint (expected to fail gracefully)
    results["detect_no_image"] = test_detect_no_image()
    
    # Summary
    print_section("Test Summary")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"{status}  {test_name}")
    
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} tests failed")
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Cannot connect to {BASE_URL}")
        print("Make sure the API server is running:")
        print("  python -m rapid.api.main")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
