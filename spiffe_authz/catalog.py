"""Agent catalog management."""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional


class AgentCatalog:
    """Loads and manages the agent registry from JSON."""
    
    def __init__(self, catalog_path: Optional[str] = None):
        """Initialize the catalog loader.
        
        Args:
            catalog_path: Path to agents.json file. If None, uses default location.
        """
        if catalog_path is None:
            catalog_path = self._get_default_catalog_path()
        self.catalog_path = Path(catalog_path)
        self._agents_by_id: Dict[str, dict] = {}
        self._load_catalog()
    
    def _get_default_catalog_path(self) -> str:
        """Get the default catalog path relative to project root."""
        current_dir = Path(__file__).parent.parent
        return str(current_dir / "config" / "agents.json")
    
    def _load_catalog(self) -> None:
        """Load the agent catalog from JSON file."""
        if not self.catalog_path.exists():
            raise FileNotFoundError(
                f"Agent catalog not found at {self.catalog_path}. "
                "Please create config/agents.json with agent definitions."
            )
        
        try:
            with open(self.catalog_path, 'r') as f:
                data = json.load(f)
            
            if "agents" not in data:
                raise ValueError("Catalog JSON must have an 'agents' array")
            
            agents = data["agents"]
            if not isinstance(agents, list):
                raise ValueError("'agents' must be an array")
            
            for agent in agents:
                self._validate_agent(agent)
                spiffe_id = agent["spiffe_id"]
                if spiffe_id in self._agents_by_id:
                    raise ValueError(f"Duplicate SPIFFE ID in catalog: {spiffe_id}")
                self._agents_by_id[spiffe_id] = agent
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in catalog file: {e}")
    
    def _validate_agent(self, agent: dict) -> None:
        """Validate agent structure."""
        required_fields = ["spiffe_id", "name", "scopes"]
        for field in required_fields:
            if field not in agent:
                raise ValueError(f"Agent missing required field: {field}")
        
        if not isinstance(agent["scopes"], list):
            raise ValueError(f"Agent scopes must be a list for {agent['spiffe_id']}")
        
        if not agent["spiffe_id"].startswith("spiffe://"):
            raise ValueError(f"Invalid SPIFFE ID format: {agent['spiffe_id']}")
    
    def get_agent(self, spiffe_id: str) -> Optional[dict]:
        """Get agent by SPIFFE ID.
        
        Args:
            spiffe_id: The SPIFFE ID to look up
            
        Returns:
            Agent dict with name and scopes, or None if not found
        """
        return self._agents_by_id.get(spiffe_id)
    
    def has_scope(self, spiffe_id: str, scope: str) -> bool:
        """Check if an agent has a specific scope.
        
        Args:
            spiffe_id: The SPIFFE ID to check
            scope: The scope to check for (e.g., "database:read")
            
        Returns:
            True if agent exists and has the scope, False otherwise
        """
        agent = self.get_agent(spiffe_id)
        if agent is None:
            return False
        return scope in agent["scopes"]
    
    def list_agents(self) -> List[dict]:
        """Get all registered agents.
        
        Returns:
            List of all agent dicts
        """
        return list(self._agents_by_id.values())
    
    def reload(self) -> None:
        """Reload the catalog from disk."""
        self._agents_by_id.clear()
        self._load_catalog()
