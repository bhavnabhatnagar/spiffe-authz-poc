#!/usr/bin/env python3
"""Test script to verify the authorization service without SPIRE.

This script mocks the SVID validation and tests the catalog and authorization logic.
"""

import sys
import os

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from spiffe_authz.catalog import AgentCatalog
from spiffe_authz.authz import AuthorizationEngine


def test_catalog():
    """Test that the catalog loads correctly."""
    print("=" * 60)
    print("Testing Agent Catalog")
    print("=" * 60)
    
    try:
        catalog = AgentCatalog()
        agents = catalog.list_agents()
        print(f"✅ Loaded {len(agents)} agents from catalog\n")
        
        for agent in agents:
            print(f"Agent: {agent['name']}")
            print(f"  SPIFFE ID: {agent['spiffe_id']}")
            print(f"  Scopes: {', '.join(agent['scopes'])}")
            print()
        
        return catalog
    except Exception as e:
        print(f"❌ Error loading catalog: {e}")
        sys.exit(1)


def test_authorization(catalog):
    """Test authorization decisions."""
    print("=" * 60)
    print("Testing Authorization Engine")
    print("=" * 60)
    
    authz = AuthorizationEngine(catalog)
    
    # Test cases
    test_cases = [
        {
            "spiffe_id": "spiffe://example.org/workload/backend",
            "scope": "database:read",
            "expected": True
        },
        {
            "spiffe_id": "spiffe://example.org/workload/backend",
            "scope": "database:write",
            "expected": True
        },
        {
            "spiffe_id": "spiffe://example.org/workload/frontend",
            "scope": "api:read",
            "expected": True
        },
        {
            "spiffe_id": "spiffe://example.org/workload/frontend",
            "scope": "database:write",
            "expected": False
        },
        {
            "spiffe_id": "spiffe://example.org/workload/unknown",
            "scope": "any:scope",
            "expected": False
        },
    ]
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        decision = authz.authorize(test["spiffe_id"], test["scope"])
        
        if decision.authorized == test["expected"]:
            print(f"✅ Test {i} PASSED")
            passed += 1
        else:
            print(f"❌ Test {i} FAILED")
            failed += 1
        
        print(f"   SPIFFE ID: {test['spiffe_id']}")
        print(f"   Scope: {test['scope']}")
        print(f"   Expected: {test['expected']}, Got: {decision.authorized}")
        if decision.reason:
            print(f"   Reason: {decision.reason}")
        print()
    
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


def main():
    """Run all tests."""
    print("\n🧪 SPIFFE Authorization Service - Test Suite")
    print("This test runs WITHOUT needing SPIRE installed\n")
    
    # Test catalog
    catalog = test_catalog()
    
    # Test authorization
    success = test_authorization(catalog)
    
    if success:
        print("\n✅ All tests passed!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run the service: python run.py")
        print("3. Test the API: curl http://localhost:8000/health")
        print("\nNote: The service will fail to start without SPIRE.")
        print("To test with real SVIDs, you'll need to set up SPIRE.")
    else:
        print("\n❌ Some tests failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
