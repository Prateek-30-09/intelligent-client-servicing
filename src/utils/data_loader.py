"""Load and manage mock data from JSON files."""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


class DataLoader:
    """Manages access to mock data with deterministic guarantees."""

    def __init__(self):
        self.clients = self._load_json("client_profiles.json")["clients"]
        self.preferences = self._load_json("preferences.json")["preferences"]
        self.tickets = self._load_json("ticket_templates.json")["tickets"]
        self.categories = self._load_json("ticket_templates.json")["categories"]
        self.policies = self._load_json("policies.json")["policies"]

    @staticmethod
    def _load_json(filename: str) -> Dict[str, Any]:
        """Load JSON file, raise exception if missing (fail-fast)."""
        filepath = DATA_DIR / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Data file not found: {filepath}")
        with open(filepath, 'r') as f:
            return json.load(f)

    def get_client(self, client_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve client profile. Returns None if not found (no hallucination)."""
        return self.clients.get(client_id)

    def get_all_clients(self) -> Dict[str, Any]:
        """Get all clients (for batch operations)."""
        return self.clients.copy()

    def get_preference(self, client_id: str, key: str, default: Any = None) -> Any:
        """Get single preference. NEVER invents values."""
        if client_id not in self.preferences:
            return default
        return self.preferences[client_id].get(key, default)

    def set_preference(self, client_id: str, key: str, value: Any) -> bool:
        """Set preference. Returns False if client not found."""
        if client_id not in self.clients:
            return False
        if client_id not in self.preferences:
            self.preferences[client_id] = {"client_id": client_id}
        self.preferences[client_id][key] = value
        return True

    def get_ticket(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve ticket. Returns None if not found."""
        return self.tickets.get(ticket_id)

    def update_ticket_status(self, ticket_id: str, status: str) -> bool:
        """Update ticket status. Returns False if ticket not found."""
        if ticket_id not in self.tickets:
            return False
        self.tickets[ticket_id]["status"] = status
        return True

    def get_category_info(self, category: str) -> Optional[Dict[str, Any]]:
        """Get ticket category configuration."""
        return self.categories.get(category)

    def get_policy(self, policy_name: str) -> Optional[Dict[str, Any]]:
        """Get policy configuration."""
        return self.policies.get(policy_name)

    def list_client_tickets(self, client_id: str) -> list:
        """Get all open tickets for a client."""
        return [t for t in self.tickets.values() if t["client_id"] == client_id and t["status"] == "open"]
