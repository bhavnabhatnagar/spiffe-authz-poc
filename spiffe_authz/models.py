"""Pydantic models for request/response schemas."""

from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class AuthorizeRequest(BaseModel):
    """Authorization request payload."""
    
    svid_token: Optional[str] = Field(
        None, 
        description="JWT-SVID token string (provide either this or x509_pem)"
    )
    x509_pem: Optional[str] = Field(
        None,
        description="X.509 certificate chain in PEM format (provide either this or svid_token)"
    )
    requested_scopes: List[str] = Field(
        ...,
        description="List of resource:action scopes being requested (e.g., ['database:read', 'cache:write'])"
    )
    
    @field_validator('requested_scopes')
    @classmethod
    def validate_scope_format(cls, v: List[str]) -> List[str]:
        """Validate all scopes follow resource:action format."""
        if not v:
            raise ValueError("At least one scope must be requested")
        for scope in v:
            if ':' not in scope:
                raise ValueError(f"Scope '{scope}' must be in 'resource:action' format (e.g., 'database:read')")
        return v
    
    def model_post_init(self, __context) -> None:
        """Validate exactly one SVID type is provided."""
        if self.svid_token is None and self.x509_pem is None:
            raise ValueError("Must provide either svid_token or x509_pem")
        if self.svid_token is not None and self.x509_pem is not None:
            raise ValueError("Cannot provide both svid_token and x509_pem")


class AuthorizeResponse(BaseModel):
    """Authorization decision response."""
    
    authorized: bool = Field(
        ...,
        description="Whether ALL requested scopes are authorized"
    )
    spiffe_id: str = Field(
        ...,
        description="The validated SPIFFE ID from the SVID"
    )
    agent_name: Optional[str] = Field(
        None,
        description="Human-readable agent name from catalog"
    )
    authorized_scopes: List[str] = Field(
        default_factory=list,
        description="Scopes that were authorized"
    )
    denied_scopes: List[str] = Field(
        default_factory=list,
        description="Scopes that were denied"
    )
    agent_scopes: List[str] = Field(
        default_factory=list,
        description="All scopes available to the agent"
    )
    is_attenuated: bool = Field(
        default=False,
        description="True if requested scopes are a subset of agent scopes (scope attenuation)"
    )
    reason: Optional[str] = Field(
        None,
        description="Explanation for denial or partial authorization"
    )


class ErrorResponse(BaseModel):
    """Error response for failed requests."""
    
    error: str = Field(
        ...,
        description="Error type or code"
    )
    message: str = Field(
        ...,
        description="Human-readable error message"
    )
    details: Optional[str] = Field(
        None,
        description="Additional error details"
    )
