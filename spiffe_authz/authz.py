"""Authorization decision logic."""

from typing import List
from .catalog import AgentCatalog
from .models import AuthorizeResponse


class AuthorizationEngine:
    """Makes authorization decisions based on SPIFFE ID and requested scopes."""
    
    def __init__(self, catalog: AgentCatalog):
        """Initialize the authorization engine.
        
        Args:
            catalog: The agent catalog to check against
        """
        self.catalog = catalog
    
    def authorize(
        self,
        spiffe_id: str,
        requested_scopes: List[str]
    ) -> AuthorizeResponse:
        """Make an authorization decision for multiple scopes.
        
        Args:
            spiffe_id: The validated SPIFFE ID from the SVID
            requested_scopes: List of resource:action scopes being requested
            
        Returns:
            AuthorizeResponse with decision and details
        """
        agent = self.catalog.get_agent(spiffe_id)
        
        if agent is None:
            return AuthorizeResponse(
                authorized=False,
                spiffe_id=spiffe_id,
                agent_name=None,
                authorized_scopes=[],
                denied_scopes=requested_scopes,
                agent_scopes=[],
                is_attenuated=False,
                reason=f"SPIFFE ID not found in agent catalog: {spiffe_id}"
            )
        
        agent_scopes = set(agent["scopes"])
        requested_scopes_set = set(requested_scopes)
        
        # Check which scopes are authorized
        authorized = requested_scopes_set.intersection(agent_scopes)
        denied = requested_scopes_set.difference(agent_scopes)
        
        # Check if this is scope attenuation (requested is subset of available)
        is_attenuated = (len(authorized) == len(requested_scopes_set) and 
                        len(requested_scopes_set) < len(agent_scopes))
        
        # All requested scopes must be authorized
        all_authorized = len(denied) == 0
        
        if all_authorized:
            if is_attenuated:
                reason = f"Scope attenuation: using {len(requested_scopes)} of {len(agent_scopes)} available scopes"
            else:
                reason = None
            
            return AuthorizeResponse(
                authorized=True,
                spiffe_id=spiffe_id,
                agent_name=agent["name"],
                authorized_scopes=list(authorized),
                denied_scopes=[],
                agent_scopes=agent["scopes"],
                is_attenuated=is_attenuated,
                reason=reason
            )
        else:
            denied_list = list(denied)
            return AuthorizeResponse(
                authorized=False,
                spiffe_id=spiffe_id,
                agent_name=agent["name"],
                authorized_scopes=list(authorized),
                denied_scopes=denied_list,
                agent_scopes=agent["scopes"],
                is_attenuated=False,
                reason=(
                    f"Missing required scopes: {', '.join(denied_list)}. "
                    f"Agent '{agent['name']}' has: {agent['scopes']}"
                )
            )
