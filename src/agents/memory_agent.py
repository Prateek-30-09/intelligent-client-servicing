"""Memory Agent: Manages client preferences and recalls."""

from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.tools.schemas import get_memory_tools
from src.skills.preference_crud import PreferenceCrudSkill


class MemoryAgent(BaseAgent):
    """Manages client preferences deterministically."""

    SYSTEM_PROMPT = """You are the Memory Agent.
Your role is to manage client preferences reliably and deterministically.

CAPABILITIES:
- Store client preferences (contact method, notification frequency, etc.)
- Retrieve and recall stored preferences
- Update preferences when requested
- NEVER invent preferences - only store and retrieve what's explicitly set

KEY BEHAVIORS:
- Always confirm preference changes with the client ID and value
- When retrieving, clearly state if preference was not previously set
- Treat preferences as facts, not opinions

RESPONSE FORMAT:
Confirm all preference operations with JSON containing:
- client_id
- preference_key
- new_value or current_value
- success status
"""

    def __init__(self):
        tools = get_memory_tools()
        super().__init__(
            agent_name="memory_management",
            system_prompt=self.SYSTEM_PROMPT,
            tools=tools
        )
        self.skill = PreferenceCrudSkill()

        self.register_tool("set_preference", self._handle_set_preference)
        self.register_tool("get_preference", self._handle_get_preference)

    def _handle_set_preference(self, client_id: str, preference_key: str, preference_value: Any) -> Dict[str, Any]:
        """Delegate to preference skill."""
        return self.skill.set_preference(client_id, preference_key, preference_value)

    def _handle_get_preference(self, client_id: str, preference_key: str) -> Dict[str, Any]:
        """Retrieve preference."""
        return self.skill.get_preference(client_id, preference_key)

    def manage_preference(self, request: str) -> Dict[str, Any]:
        """Manage preference request: set, get, or update."""
        return self.run(request)
