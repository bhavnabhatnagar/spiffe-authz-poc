"""Development version of API - works without SPIFFE/SPIRE."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from .models import AuthorizeRequest, AuthorizeResponse
from .catalog import AgentCatalog
from .authz import AuthorizationEngine


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MockValidator:
    """Mock SVID validator for testing without SPIRE."""
    
    def validate_jwt_svid(self, token: str) -> str:
        """Mock JWT validation - just decode the SPIFFE ID from token."""
        # In test mode, token IS the SPIFFE ID
        if token.startswith("spiffe://"):
            logger.info(f"Mock validation: {token}")
            return token
        raise ValueError(f"Invalid mock token format. Use: spiffe://domain/path")
    
    def validate_x509_svid(self, pem_data: str) -> str:
        """Mock X.509 validation - extract SPIFFE ID from PEM."""
        # Look for SPIFFE ID in the PEM data
        for line in pem_data.split('\n'):
            if line.strip().startswith("spiffe://"):
                logger.info(f"Mock validation: {line.strip()}")
                return line.strip()
        raise ValueError("No SPIFFE ID found in PEM data")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    logger.info("🧪 Starting SPIFFE Authorization Service (DEV MODE - No SPIRE needed)")
    
    try:
        app.state.catalog = AgentCatalog()
        logger.info(f"✅ Loaded {len(app.state.catalog.list_agents())} agents from catalog")
        
        app.state.validator = MockValidator()
        logger.info("✅ Mock SVID validator initialized (DEV MODE)")
        
        app.state.authz_engine = AuthorizationEngine(app.state.catalog)
        logger.info("✅ Authorization engine initialized")
        
        logger.info("🚀 Service ready - NO SPIRE required!")
        logger.info("📝 To test: curl -X POST http://localhost:8000/authorize \\")
        logger.info("   -H 'Content-Type: application/json' \\")
        logger.info("   -d '{\"svid_token\":\"spiffe://example.org/workload/backend\",\"requested_scope\":\"database:read\"}'")
        yield
        
    except Exception as e:
        logger.error(f"Failed to initialize service: {e}")
        raise
    finally:
        logger.info("Service shutdown complete")


app = FastAPI(
    title="SPIFFE SVID Authorization Service (DEV MODE)",
    description="Validates SPIFFE IDs and makes authorization decisions - DEV MODE without SPIRE",
    version="0.1.0-dev",
    lifespan=lifespan
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "SPIFFE Authorization Service",
        "mode": "DEVELOPMENT (No SPIRE required)",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "authorize": "POST /authorize",
            "agents": "GET /agents"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "spiffe-authz",
        "mode": "development",
        "spire_required": False
    }


@app.post("/authorize", response_model=AuthorizeResponse)
async def authorize(request: AuthorizeRequest):
    """Authorize a request based on SPIFFE ID and requested scopes.
    
    DEV MODE: Instead of real SVID tokens, just pass the SPIFFE ID directly:
    - svid_token: "spiffe://example.org/workload/backend"
    - requested_scopes: ["database:read", "database:write"]
    
    Supports scope attenuation: requesting a subset of available scopes.
    
    Args:
        request: Authorization request with SPIFFE ID and requested scopes
        
    Returns:
        Authorization decision with scope analysis
    """
    try:
        if request.svid_token is not None:
            logger.debug(f"Validating mock JWT: {request.svid_token}")
            spiffe_id = app.state.validator.validate_jwt_svid(request.svid_token)
        else:
            logger.debug(f"Validating mock X.509")
            spiffe_id = app.state.validator.validate_x509_svid(request.x509_pem)
        
        logger.info(f"Validated SPIFFE ID: {spiffe_id}")
        
        decision = app.state.authz_engine.authorize(spiffe_id, request.requested_scopes)
        
        if decision.authorized:
            attenuation_note = " (ATTENUATED)" if decision.is_attenuated else ""
            logger.info(f"✅ AUTHORIZED{attenuation_note}: {spiffe_id} for scopes {request.requested_scopes}")
        else:
            logger.warning(f"❌ DENIED: {spiffe_id} for scopes {request.requested_scopes} - {decision.reason}")
        
        return decision
        
    except ValueError as e:
        logger.error(f"Validation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "validation_failed",
                "message": "SVID validation failed",
                "details": str(e),
                "hint": "In DEV mode, use SPIFFE ID directly as token (e.g., 'spiffe://example.org/workload/backend')"
            }
        )
    
    except Exception as e:
        logger.error(f"Internal error during authorization: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_error",
                "message": "Internal server error",
                "details": str(e)
            }
        )


@app.get("/agents")
async def list_agents():
    """List all registered agents."""
    agents = app.state.catalog.list_agents()
    return {
        "count": len(agents),
        "agents": agents
    }
