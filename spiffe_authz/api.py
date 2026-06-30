"""FastAPI REST endpoints for SPIFFE authorization service."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse

from .models import AuthorizeRequest, AuthorizeResponse, ErrorResponse
from .catalog import AgentCatalog
from .validator import SVIDValidator, ValidationError
from .authz import AuthorizationEngine


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AppState:
    """Application state container."""
    catalog: AgentCatalog
    validator: SVIDValidator
    authz_engine: AuthorizationEngine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    logger.info("Starting SPIFFE Authorization Service...")
    
    try:
        app.state.catalog = AgentCatalog()
        logger.info(f"Loaded {len(app.state.catalog.list_agents())} agents from catalog")
        
        app.state.validator = SVIDValidator()
        logger.info("SVID validator initialized")
        
        app.state.authz_engine = AuthorizationEngine(app.state.catalog)
        logger.info("Authorization engine initialized")
        
        logger.info("Service ready to accept requests")
        yield
        
    except Exception as e:
        logger.error(f"Failed to initialize service: {e}")
        raise
    finally:
        if hasattr(app.state, 'validator'):
            app.state.validator.close()
        logger.info("Service shutdown complete")


app = FastAPI(
    title="SPIFFE SVID Authorization Service",
    description="Validates SPIFFE SVIDs and makes authorization decisions based on requested scopes",
    version="0.1.0",
    lifespan=lifespan
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "spiffe-authz"}


@app.post(
    "/authorize",
    response_model=AuthorizeResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        401: {"model": ErrorResponse, "description": "Unauthorized - SVID validation failed"},
        404: {"model": ErrorResponse, "description": "Not Found - SPIFFE ID not in catalog"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    }
)
async def authorize(request: AuthorizeRequest):
    """Authorize a request based on SVID and requested scope.
    
    Validates the provided JWT or X.509 SVID, extracts the SPIFFE ID,
    looks it up in the agent catalog, and checks if the requested scope
    is allowed for that agent.
    
    Args:
        request: Authorization request with SVID and requested scope
        
    Returns:
        Authorization decision with details
        
    Raises:
        HTTPException: For various error conditions
    """
    try:
        if request.svid_token is not None:
            logger.debug("Validating JWT-SVID")
            spiffe_id = app.state.validator.validate_jwt_svid(request.svid_token)
        else:
            logger.debug("Validating X.509-SVID")
            spiffe_id = app.state.validator.validate_x509_svid(request.x509_pem)
        
        logger.info(f"Validated SPIFFE ID: {spiffe_id}")
        
        decision = app.state.authz_engine.authorize(spiffe_id, request.requested_scopes)
        
        if decision.authorized:
            logger.info(
                f"AUTHORIZED: {spiffe_id} for scopes {request.requested_scopes}"
            )
        else:
            logger.warning(
                f"DENIED: {spiffe_id} for scopes {request.requested_scopes} - {decision.reason}"
            )
        
        return decision
        
    except ValidationError as e:
        logger.error(f"SVID validation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": "validation_failed",
                "message": "SVID validation failed",
                "details": str(e)
            }
        )
    
    except ValueError as e:
        logger.error(f"Invalid request: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "invalid_request",
                "message": "Invalid request parameters",
                "details": str(e)
            }
        )
    
    except Exception as e:
        logger.error(f"Internal error during authorization: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_error",
                "message": "Internal server error",
                "details": "An unexpected error occurred"
            }
        )


@app.get("/agents")
async def list_agents():
    """List all registered agents (for debugging/admin purposes).
    
    Returns:
        List of agents with their SPIFFE IDs, names, and scopes
    """
    agents = app.state.catalog.list_agents()
    return {
        "count": len(agents),
        "agents": agents
    }
