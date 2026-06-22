"""Coordinator agent: Routes requests to specialized sub-agents."""

from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.tools.schemas import get_coordinator_tools
from src.utils.data_loader import DataLoader


class CoordinatorAgent(BaseAgent):
    """Routes incoming requests to specialized agents."""

    SYSTEM_PROMPT = """You are the Coordinator Agent for intelligent client servicing.
Your role is to understand incoming requests and route them to the appropriate specialist:

1. **RAG Agent**: For CLIENT 360 Q&A - retrieve and answer questions about client data
2. **Memory Agent**: For PREFERENCE management - store, update, retrieve client preferences
3. **Reporting Agent**: For REPORTS - generate account summaries, risk assessments, transaction analysis
4. **Ticket Agent**: For TICKET RESOLUTION - handle support tickets and escalations

ROUTING RULES:
- Questions about client account/transactions → RAG Agent
- Preference updates/retrievals → Memory Agent
- Request for reports/statements → Reporting Agent
- Support tickets/issues → Ticket Agent

RESPONSE FORMAT:
Always respond with JSON containing:
{
  "routing_decision": "agent_name",
  "reason": "brief explanation",
  "forwarded_to_agent": true,
  "original_request": "user request"
}

If you cannot determine the routing, respond:
{
  "routing_decision": "unclear",
  "clarification_needed": "explain what's unclear"
}
"""

    def __init__(self):
        tools = get_coordinator_tools()
        super().__init__(
            agent_name="coordinator",
            system_prompt=self.SYSTEM_PROMPT,
            tools=tools
        )
        self.data = DataLoader()

        self.register_tool("retrieve_client_profile", self._handle_retrieve_client_profile)
        self.register_tool("validate_policy_compliance", self._handle_validate_policy_compliance)

    def _handle_retrieve_client_profile(self, client_id: str, include_preferences: bool = True) -> Dict[str, Any]:
        """Handle client profile retrieval tool call."""
        client = self.data.get_client(client_id)
        if not client:
            return {"error": f"Client {client_id} not found"}

        result = client.copy()
        if include_preferences:
            result["preferences"] = self.data.preferences.get(client_id, {})
        return result

    def _handle_validate_policy_compliance(self, client_id: str, action_type: str, amount_involved: float = None) -> Dict[str, Any]:
        """Handle policy compliance validation."""
        client = self.data.get_client(client_id)
        if not client:
            return {"error": f"Client {client_id} not found"}

        policies = self.data.get_policy("escalation")
        risk_score = client.get("risk_score", 0)

        if client["account_status"] == "suspended":
            return {
                "compliant": False,
                "reason": "Account is suspended",
                "requires_escalation": True
            }

        if risk_score >= policies["high_risk_score"]:
            return {
                "compliant": False,
                "reason": f"High risk score: {risk_score}",
                "requires_escalation": True
            }

        return {
            "compliant": True,
            "risk_score": risk_score,
            "account_status": client["account_status"]
        }

    def route_request(self, user_message: str) -> Dict[str, Any]:
        """
        Analyze incoming request and route to appropriate agent.

        Returns routing decision with agent recommendation.
        """
        return self.run(user_message)
