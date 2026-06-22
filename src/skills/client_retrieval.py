"""RAG skill: Retrieve and assemble client 360° data for Q&A."""

from typing import Dict, Any
from src.utils.data_loader import DataLoader
from src.tools.error_categories import ClientNotFoundError


class ClientRetrievalSkill:
    """Deterministic client data retrieval for RAG."""

    def __init__(self):
        self.data = DataLoader()

    def retrieve_client_profile(self, client_id: str, include_preferences: bool = True) -> Dict[str, Any]:
        """
        Fetch complete client data: contact, account, history, preferences.

        Args:
            client_id: Unique client identifier
            include_preferences: If True, attach stored preferences

        Returns:
            dict with client data or raises ClientNotFoundError
        """
        profile = self.data.get_client(client_id)
        if not profile:
            raise ClientNotFoundError(client_id)

        result = profile.copy()

        if include_preferences:
            prefs = self.data.preferences.get(client_id, {})
            result["preferences"] = prefs

        return result

    def retrieve_client_360(self, client_id: str) -> Dict[str, Any]:
        """
        Assemble comprehensive 360° view for intelligent Q&A.
        Includes profile, transaction context, and risk indicators.
        """
        profile = self.retrieve_client_profile(client_id, include_preferences=True)

        open_tickets = self.data.list_client_tickets(client_id)
        profile["open_tickets"] = open_tickets

        return {
            "client_profile": profile,
            "open_support_tickets": len(open_tickets),
            "risk_score": profile.get("risk_score", 0),
            "account_status": profile.get("account_status"),
            "data_timestamp": "2024-06-22T00:00:00Z"
        }
