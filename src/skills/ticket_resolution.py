"""Ticket skill: Resolve tickets with policy validation."""

from typing import Dict, Any
from src.utils.data_loader import DataLoader
from src.tools.error_categories import (
    InvalidTicketError, ClientNotFoundError,
    PolicyViolationError, EscalationRequiredError
)


class TicketResolutionSkill:
    """Deterministic ticket handling with policy enforcement."""

    def __init__(self):
        self.data = DataLoader()

    def get_ticket(self, ticket_id: str) -> Dict[str, Any]:
        """Retrieve ticket details."""
        ticket = self.data.get_ticket(ticket_id)
        if not ticket:
            raise InvalidTicketError(ticket_id, "Ticket not found")
        return ticket

    def validate_ticket_compliance(self, ticket_id: str, proposed_action: str) -> Dict[str, Any]:
        """
        Check if ticket resolution complies with policies.
        Raises PolicyViolationError if escalation needed.
        """
        ticket = self.get_ticket(ticket_id)
        client_id = ticket["client_id"]

        profile = self.data.get_client(client_id)
        if not profile:
            raise ClientNotFoundError(client_id)

        policies = self.data.get_policy("escalation")
        risk_score = profile.get("risk_score", 0)
        balance = profile.get("current_balance", 0)

        if profile["account_status"] == "suspended":
            raise PolicyViolationError(
                violation_type="account_suspended",
                policy_name="escalation",
                details={"client_id": client_id, "account_status": "suspended"}
            )

        if risk_score >= policies["high_risk_score"]:
            raise PolicyViolationError(
                violation_type="high_risk_client",
                policy_name="escalation",
                details={"risk_score": risk_score, "threshold": policies["high_risk_score"]}
            )

        return {
            "status": "compliant",
            "ticket_id": ticket_id,
            "client_id": client_id,
            "risk_score": risk_score,
            "account_status": profile["account_status"],
            "message": "Ticket resolution is compliant with policies"
        }

    def resolve_ticket(self, ticket_id: str, resolution_action: str, details: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Mark ticket resolved with action taken.
        Validates compliance first, escalates if needed.
        """
        ticket = self.get_ticket(ticket_id)
        client_id = ticket["client_id"]

        try:
            self.validate_ticket_compliance(ticket_id, resolution_action)
        except PolicyViolationError as e:
            self.data.update_ticket_status(ticket_id, "escalated")
            raise EscalationRequiredError(
                reason=str(e),
                risk_indicators={
                    "ticket_id": ticket_id,
                    "original_issue": ticket["issue"],
                    "client_risk_score": self.data.get_client(client_id).get("risk_score", 0)
                }
            )

        success = self.data.update_ticket_status(ticket_id, "resolved")
        if not success:
            raise InvalidTicketError(ticket_id, "Failed to update ticket status")

        return {
            "status": "resolved",
            "ticket_id": ticket_id,
            "client_id": client_id,
            "resolution_action": resolution_action,
            "details": details or {},
            "message": f"Ticket {ticket_id} resolved with action: {resolution_action}",
            "resolved_timestamp": "2024-06-22T00:00:00Z"
        }

    def list_client_open_tickets(self, client_id: str) -> Dict[str, Any]:
        """Get all open tickets for a client."""
        if not self.data.get_client(client_id):
            raise ClientNotFoundError(client_id)

        tickets = self.data.list_client_tickets(client_id)
        return {
            "status": "success",
            "client_id": client_id,
            "open_ticket_count": len(tickets),
            "tickets": tickets
        }
