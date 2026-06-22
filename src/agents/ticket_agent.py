"""Ticket Agent: Resolves support tickets with policy enforcement."""

from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.tools.schemas import get_ticket_tools
from src.skills.ticket_resolution import TicketResolutionSkill


class TicketAgent(BaseAgent):
    """Handles ticket resolution with policy compliance."""

    SYSTEM_PROMPT = """You are the Ticket Resolution Agent.
Your role is to resolve support tickets while respecting business policies and escalation rules.

CAPABILITIES:
- Retrieve ticket details
- Validate tickets against business policies
- Resolve tickets with appropriate actions
- Escalate when policies require it

WORKFLOW:
1. Retrieve ticket details
2. Check client compliance status
3. Validate policy compliance
4. Resolve ticket or escalate as needed

ESCALATION TRIGGERS:
- Account is suspended
- Risk score is high (>= 80)
- Customer has history requiring approval
- Amount involved exceeds thresholds

RESPONSE FORMAT:
For resolution:
- ticket_id and client_id
- resolution_action taken
- reason for action
- escalation status

For escalation:
- reason ticket needs escalation
- which team should handle it
- any risk indicators
"""

    def __init__(self):
        tools = get_ticket_tools()
        super().__init__(
            agent_name="ticket_resolution",
            system_prompt=self.SYSTEM_PROMPT,
            tools=tools
        )
        self.skill = TicketResolutionSkill()

        self.register_tool("get_ticket", self._handle_get_ticket)
        self.register_tool("resolve_ticket", self._handle_resolve_ticket)
        self.register_tool("validate_policy_compliance", self._handle_validate_policy_compliance)
        self.register_tool("retrieve_client_profile", self._handle_retrieve_client_profile)

    def _handle_get_ticket(self, ticket_id: str) -> Dict[str, Any]:
        """Retrieve ticket."""
        return self.skill.get_ticket(ticket_id)

    def _handle_resolve_ticket(self, ticket_id: str, resolution_action: str, details: Dict[str, Any] = None) -> Dict[str, Any]:
        """Resolve ticket."""
        return self.skill.resolve_ticket(ticket_id, resolution_action, details)

    def _handle_validate_policy_compliance(self, client_id: str, action_type: str, amount_involved: float = None) -> Dict[str, Any]:
        """Validate policy compliance."""
        return self.skill.validate_ticket_compliance(ticket_id="", proposed_action=action_type)  # Adjusted for interface

    def _handle_retrieve_client_profile(self, client_id: str, include_preferences: bool = True) -> Dict[str, Any]:
        """Retrieve client profile."""
        from src.utils.data_loader import DataLoader
        data = DataLoader()
        client = data.get_client(client_id)
        if not client:
            return {"error": f"Client {client_id} not found"}
        return client

    def resolve_ticket(self, request: str) -> Dict[str, Any]:
        """Process ticket resolution request."""
        return self.run(request)
