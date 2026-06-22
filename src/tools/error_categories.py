"""Error categories and handling for deterministic error management."""

from enum import Enum
from typing import Dict, Any, Optional


class ErrorCategory(Enum):
    """Explicit error categories to prevent silent failures."""
    CLIENT_NOT_FOUND = "client_not_found"
    INVALID_TICKET = "invalid_ticket"
    POLICY_VIOLATION = "policy_violation"
    PREFERENCE_NOT_SET = "preference_not_set"
    INVALID_REQUEST = "invalid_request"
    HALLUCINATION_DETECTED = "hallucination_detected"
    ESCALATION_REQUIRED = "escalation_required"
    INSUFFICIENT_PERMISSIONS = "insufficient_permissions"
    DATA_INCONSISTENCY = "data_inconsistency"


class ServiceError(Exception):
    """Base error for all service-layer exceptions."""

    def __init__(
        self,
        category: ErrorCategory,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_hint: Optional[str] = None
    ):
        self.category = category
        self.message = message
        self.details = details or {}
        self.recovery_hint = recovery_hint
        super().__init__(f"[{category.value}] {message}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dict for agent response."""
        return {
            "error": self.category.value,
            "message": self.message,
            "details": self.details,
            "recovery_hint": self.recovery_hint
        }


class ClientNotFoundError(ServiceError):
    """Raised when client ID does not exist."""
    def __init__(self, client_id: str, recovery_hint: str = None):
        super().__init__(
            category=ErrorCategory.CLIENT_NOT_FOUND,
            message=f"Client ID '{client_id}' not recognized",
            details={"client_id": client_id},
            recovery_hint=recovery_hint or "Please verify the client ID and try again"
        )


class InvalidTicketError(ServiceError):
    """Raised when ticket validation fails."""
    def __init__(self, ticket_id: str, reason: str, required_fields: list = None):
        super().__init__(
            category=ErrorCategory.INVALID_TICKET,
            message=f"Ticket '{ticket_id}' validation failed: {reason}",
            details={"ticket_id": ticket_id, "required_fields": required_fields or []},
            recovery_hint="Ensure all required fields are present and valid"
        )


class PolicyViolationError(ServiceError):
    """Raised when action violates business policy."""
    def __init__(self, violation_type: str, policy_name: str, details: Dict = None):
        super().__init__(
            category=ErrorCategory.POLICY_VIOLATION,
            message=f"Policy violation: {violation_type} (Policy: {policy_name})",
            details=details or {},
            recovery_hint="Escalation required. Please contact management for approval"
        )


class PreferenceNotSetError(ServiceError):
    """Raised when required preference is not configured."""
    def __init__(self, client_id: str, preference_key: str, default_value: Any = None):
        super().__init__(
            category=ErrorCategory.PREFERENCE_NOT_SET,
            message=f"Preference '{preference_key}' not set for client {client_id}",
            details={"client_id": client_id, "preference_key": preference_key, "default_value": default_value},
            recovery_hint=f"Use set_preference({client_id}, '{preference_key}', value)"
        )


class HallucinationDetectedError(ServiceError):
    """Raised when inconsistency detected between agent claim and actual data."""
    def __init__(self, claim: str, actual_fact: str, source: str):
        super().__init__(
            category=ErrorCategory.HALLUCINATION_DETECTED,
            message=f"Inconsistency detected: claimed '{claim}' but actual is '{actual_fact}'",
            details={"claim": claim, "actual_fact": actual_fact, "source": source},
            recovery_hint="Please retrieve the data via tool call instead of stating it directly"
        )


class EscalationRequiredError(ServiceError):
    """Raised when action requires manager approval."""
    def __init__(self, reason: str, risk_indicators: Dict = None):
        super().__init__(
            category=ErrorCategory.ESCALATION_REQUIRED,
            message=f"Escalation required: {reason}",
            details=risk_indicators or {},
            recovery_hint="This ticket has been escalated to management for review"
        )


def handle_service_error(error: ServiceError, agent_name: str = "unknown") -> Dict[str, Any]:
    """Format service error for agent consumption."""
    return {
        "status": "error",
        "agent": agent_name,
        "error_details": error.to_dict()
    }
