#!/usr/bin/env python3
"""Entry point for SPIFFE Authorization Service - DEV MODE (No SPIRE needed)."""

import os
import sys
import uvicorn


def main():
    """Run the SPIFFE Authorization Service in DEV mode."""
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8001"))  # Default to 8001 for dev mode to match frontend
    reload = os.getenv("RELOAD", "false").lower() == "true"
    log_level = os.getenv("LOG_LEVEL", "info").lower()
    
    print("=" * 60)
    print("🧪 SPIFFE Authorization Service - DEV MODE")
    print("=" * 60)
    print(f"Starting on {host}:{port}")
    print(f"Mode: DEVELOPMENT (No SPIRE required)")
    print(f"Reload: {reload}")
    print(f"Log level: {log_level}")
    print()
    print("📝 API Docs: http://localhost:{port}/docs")
    print("🔍 Health: http://localhost:{port}/health")
    print()
    print("Test authorization:")
    print("  curl -X POST http://localhost:8000/authorize \\")
    print("    -H 'Content-Type: application/json' \\")
    print("    -d '{\"svid_token\":\"spiffe://example.org/workload/backend\",\"requested_scope\":\"database:read\"}'")
    print()
    print("=" * 60)
    print()
    
    try:
        uvicorn.run(
            "spiffe_authz.api_dev:app",
            host=host,
            port=port,
            reload=reload,
            log_level=log_level
        )
    except KeyboardInterrupt:
        print("\nShutting down gracefully...")
        sys.exit(0)
    except Exception as e:
        print(f"Failed to start service: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
