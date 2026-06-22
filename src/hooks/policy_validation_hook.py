"""Hook: Policy validation - enforce business rules and escalation policies."""

from typing import Dict, Any, List, Tuple
from src.utils.data_loader import DataLoader
from src.tools.error_categories import ErrorCategory


class PolicyValidationHook:
    """Validates actions against business policies."""

    def __init__(self):
        self.data = DataLoader()

    def check_client_eligibility(self, client_id: str) -> Tuple[bool, str, List[str]]:
        """
        Check if client is eligible for normal processing.

        Returns: (eligible, reason, risk_flags)
        """
        client = self.data.get_client(client_id)
        if not client:
            return False, "Client not found", []

        risk_flags = []

        if client["account_status"] == "suspended":
            return False, "Account is suspended - escalation required", ["suspended_account"]

        policies = self.data.get_policy("escalation")
        risk_score = client.get("risk_score", 0)

        if risk_score >= policies["high_risk_score"]:
            risk_flags.append(f"high_risk_score_{risk_score}")

        return True, "Eligible for normal processing", risk_flags

    def check_ticket_auto_resolution(self, ticket_id: str) -> Tuple[bool, str]:
        """
        Check if ticket can be auto-resolved or requires escalation.

        Returns: (can_auto_resolve, reason)
        """
        ticket = self.data.get_ticket(ticket_id)
        if not ticket:
            return False, "Ticket not found"

        client_id = ticket["client_id"]
        eligible, reason, flags = self.check_client_eligibility(client_id)

        if not eligible:
            return False, reason

        category = ticket.get("category")
        category_config = self.data.get_category_info(category)

        if not category_config:
            return False, f"Unknown ticket category: {category}"

        if category_config.get("requires_manager_approval"):
            return False, f"Category '{category}' requires manager approval"

        return True, "OK - can auto-resolve"

    def check_escalation_needed(self, client_id: str, action_type: str, amount: float = None) -> Dict[str, Any]:
        """
        Comprehensive check for escalation needs.

        Returns dict with escalation requirements.
        """
        eligible, reason, flags = self.check_client_eligibility(client_id)

        result = {
            "client_id": client_id,
            "action_type": action_type,
            "amount": amount,
            "requires_escalation": False,
            "escalation_reasons": [],
            "risk_flags": flags
        }

        if not eligible:
            result["requires_escalation"] = True
            result["escalation_reasons"].append(reason)

        if amount:
            policies = self.data.get_policy("ticket_resolution")
            if amount > policies.get("max_auto_resolution_amount", float('inf')):
                result["requires_escalation"] = True
                result["escalation_reasons"].append(f"Amount ${amount} exceeds auto-resolution limit")

        return result

    def validate_action_compliance(self, client_id: str, action_type: str) -> Dict[str, Any]:
        """
        Validate that proposed action complies with policies.

        Returns compliance status.
        """
        client = self.data.get_client(client_id)
        if not client:
            return {
                "compliant": False,
                "error": f"Client {client_id} not found",
                "error_category": ErrorCategory.CLIENT_NOT_FOUND.value
            }

        eligible, reason, flags = self.check_client_eligibility(client_id)
        if not eligible:
            return {
                "compliant": False,
                "error": reason,
                "error_category": ErrorCategory.POLICY_VIOLATION.value,
                "risk_flags": flags,
                "requires_escalation": True
            }

        return {
            "compliant": True,
            "client_id": client_id,
            "action_type": action_type,
            "account_status": client["account_status"],
            "risk_score": client.get("risk_score", 0)
        }
