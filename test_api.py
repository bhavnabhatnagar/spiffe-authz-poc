#!/usr/bin/env python3
"""Test the authorization service in dev mode."""

import json
import requests
import sys

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint."""
    print("\n" + "=" * 60)
    print("Testing Health Endpoint")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_list_agents():
    """Test list agents endpoint."""
    print("\n" + "=" * 60)
    print("Testing List Agents Endpoint")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/agents")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {data['count']} agents:")
    for agent in data['agents']:
        print(f"  - {agent['name']}: {agent['spiffe_id']}")
    return response.status_code == 200


def test_authorization(spiffe_id, scope, expected_authorized):
    """Test authorization endpoint."""
    payload = {
        "svid_token": spiffe_id,
        "x509_pem": None,
        "requested_scope": scope
    }
    
    response = requests.post(
        f"{BASE_URL}/authorize",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    result = response.json()
    success = result.get("authorized") == expected_authorized
    
    status_icon = "✅" if success else "❌"
    auth_icon = "✅ ALLOWED" if result.get("authorized") else "❌ DENIED"
    
    print(f"{status_icon} Test: {spiffe_id} -> {scope}")
    print(f"   Expected: {expected_authorized}, Got: {result.get('authorized')}")
    print(f"   Result: {auth_icon}")
    if result.get("reason"):
        print(f"   Reason: {result.get('reason')}")
    
    return success


def main():
    """Run all tests."""
    print("\n🧪 SPIFFE Authorization Service - Integration Tests")
    print("=" * 60)
    print("Make sure the service is running: python3 run_dev.py")
    print("=" * 60)
    
    try:
        # Test health
        if not test_health():
            print("\n❌ Health check failed!")
            sys.exit(1)
        
        # List agents
        if not test_list_agents():
            print("\n❌ List agents failed!")
            sys.exit(1)
        
        # Test authorization
        print("\n" + "=" * 60)
        print("Testing Authorization Decisions")
        print("=" * 60)
        
        tests = [
            ("spiffe://example.org/workload/backend", "database:read", True),
            ("spiffe://example.org/workload/backend", "database:write", True),
            ("spiffe://example.org/workload/frontend", "api:read", True),
            ("spiffe://example.org/workload/frontend", "database:write", False),
            ("spiffe://example.org/workload/analytics", "database:read", True),
            ("spiffe://example.org/workload/analytics", "database:write", False),
            ("spiffe://example.org/workload/unknown", "any:scope", False),
        ]
        
        passed = 0
        failed = 0
        
        for spiffe_id, scope, expected in tests:
            if test_authorization(spiffe_id, scope, expected):
                passed += 1
            else:
                failed += 1
            print()
        
        # Summary
        print("=" * 60)
        print(f"Results: {passed} passed, {failed} failed")
        print("=" * 60)
        
        if failed == 0:
            print("\n✅ All tests passed!")
            print("\n🎉 Your SPIFFE Authorization Service is working perfectly!")
            sys.exit(0)
        else:
            print(f"\n❌ {failed} tests failed")
            sys.exit(1)
            
    except requests.exceptions.ConnectionError:
        print("\n❌ Could not connect to service!")
        print("Make sure the service is running: python3 run_dev.py")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
