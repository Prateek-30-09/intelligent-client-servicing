"""Memory skill: Manage client preferences with deterministic CRUD."""

from typing import Any, Dict
from src.utils.data_loader import DataLoader
from src.tools.error_categories import (
    ClientNotFoundError, PreferenceNotSetError
)


class PreferenceCrudSkill:
    """Deterministic preference management."""

    def __init__(self):
        self.data = DataLoader()

    def set_preference(self, client_id: str, preference_key: str, preference_value: Any) -> Dict[str, Any]:
        """
        Store or update client preference.

        Args:
            client_id: Target client
            preference_key: Preference to set
            preference_value: New value

        Returns:
            Success status or raises ClientNotFoundError
        """
        if not self.data.get_client(client_id):
            raise ClientNotFoundError(client_id)

        success = self.data.set_preference(client_id, preference_key, preference_value)
        if not success:
            raise ClientNotFoundError(client_id)

        return {
            "status": "success",
            "client_id": client_id,
            "preference_key": preference_key,
            "preference_value": preference_value,
            "message": f"Preference '{preference_key}' set to '{preference_value}'"
        }

    def get_preference(self, client_id: str, preference_key: str, default: Any = None) -> Dict[str, Any]:
        """
        Retrieve single preference. NEVER invents values.

        Returns:
            dict with preference value or None if not set (never hallucinated)
        """
        if not self.data.get_client(client_id):
            raise ClientNotFoundError(client_id)

        value = self.data.get_preference(client_id, preference_key, default)

        return {
            "status": "success",
            "client_id": client_id,
            "preference_key": preference_key,
            "preference_value": value,
            "is_default": value == default
        }

    def get_all_preferences(self, client_id: str) -> Dict[str, Any]:
        """Get all stored preferences for a client."""
        if not self.data.get_client(client_id):
            raise ClientNotFoundError(client_id)

        prefs = self.data.preferences.get(client_id, {})
        return {
            "status": "success",
            "client_id": client_id,
            "preferences": prefs,
            "count": len(prefs)
        }
