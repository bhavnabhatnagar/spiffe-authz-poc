#!/usr/bin/env python3
"""Entry point for SPIFFE Authorization Service."""

import os
import sys
import uvicorn


def main():
    """Run the SPIFFE Authorization Service."""
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "false").lower() == "true"
    log_level = os.getenv("LOG_LEVEL", "info").lower()
    
    print(f"Starting SPIFFE Authorization Service on {host}:{port}")
    print(f"SPIFFE Workload API socket: {os.getenv('SPIFFE_ENDPOINT_SOCKET', 'default')}")
    print(f"Reload mode: {reload}")
    print(f"Log level: {log_level}")
    print()
    
    try:
        uvicorn.run(
            "spiffe_authz.api:app",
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
