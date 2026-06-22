"""Hook: Pre-request validation - ensure all requests are valid before processing."""

import json
from typing import Dict, Any, Tuple
from src.utils.data_loader import DataLoader
from src.tools.error_categories import ErrorCategory


class PreRequestValidationHook:
    """Pre-request validation hook - runs before any agent processes a request."""

    def __init__(self):
        self.data = DataLoader()

    def validate_client_exists(self, client_id: str) -> Tuple[bool, str]:
        """Validate client ID exists in database."""
        if not client_id:
            return False, "client_id is required"
        if not self.data.get_client(client_id):
            return False, f"Client {client_id} not found in database"
        return True, "OK"

    def validate_ticket_exists(self, ticket_id: str) -> Tuple[bool, str]:
        """Validate ticket ID exists."""
        if not ticket_id:
            return False, "ticket_id is required"
        if not self.data.get_ticket(ticket_id):
            return False, f"Ticket {ticket_id} not found"
        return True, "OK"

    def validate_request_structure(self, request: Dict[str, Any], required_fields: list) -> Tuple[bool, str]:
        """Validate request has required fields."""
        missing = [f for f in required_fields if f not in request]
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        return True, "OK"

    def pre_process_rag_request(self, client_id: str, query: str) -> Dict[str, Any]:
        """Validate RAG request before processing."""
        valid, msg = self.validate_client_exists(client_id)
        if not valid:
            return {
                "status": "validation_failed",
                "error": msg,
                "error_category": ErrorCategory.CLIENT_NOT_FOUND.value
            }

        if not query or not query.strip():
            return {
                "status": "validation_failed",
                "error": "Query cannot be empty",
                "error_category": ErrorCategory.INVALID_REQUEST.value
            }

        return {
            "status": "valid",
            "client_id": client_id,
            "query": query,
            "validation_timestamp": "2024-06-22T00:00:00Z"
        }

    def pre_process_ticket_request(self, ticket_id: str) -> Dict[str, Any]:
        """Validate ticket request before processing."""
        valid, msg = self.validate_ticket_exists(ticket_id)
        if not valid:
            return {
                "status": "validation_failed",
                "error": msg,
                "error_category": ErrorCategory.INVALID_TICKET.value
            }

        ticket = self.data.get_ticket(ticket_id)
        client_id = ticket["client_id"]

        client_valid, client_msg = self.validate_client_exists(client_id)
        if not client_valid:
            return {
                "status": "validation_failed",
                "error": f"Ticket client {client_msg}",
                "error_category": ErrorCategory.CLIENT_NOT_FOUND.value
            }

        return {
            "status": "valid",
            "ticket_id": ticket_id,
            "client_id": client_id,
            "issue": ticket["issue"],
            "validation_timestamp": "2024-06-22T00:00:00Z"
        }

    def pre_process_preference_request(self, client_id: str, operation: str) -> Dict[str, Any]:
        """Validate preference request."""
        valid, msg = self.validate_client_exists(client_id)
        if not valid:
            return {
                "status": "validation_failed",
                "error": msg,
                "error_category": ErrorCategory.CLIENT_NOT_FOUND.value
            }

        if operation not in ["get", "set", "list"]:
            return {
                "status": "validation_failed",
                "error": f"Unknown operation: {operation}. Must be: get, set, or list",
                "error_category": ErrorCategory.INVALID_REQUEST.value
            }

        return {
            "status": "valid",
            "client_id": client_id,
            "operation": operation,
            "validation_timestamp": "2024-06-22T00:00:00Z"
        }

    def pre_process_report_request(self, client_id: str, report_type: str) -> Dict[str, Any]:
        """Validate report request."""
        valid, msg = self.validate_client_exists(client_id)
        if not valid:
            return {
                "status": "validation_failed",
                "error": msg,
                "error_category": ErrorCategory.CLIENT_NOT_FOUND.value
            }

        valid_types = ["account_summary", "risk_assessment", "transaction_analysis"]
        if report_type not in valid_types:
            return {
                "status": "validation_failed",
                "error": f"Unknown report type: {report_type}. Must be one of: {', '.join(valid_types)}",
                "error_category": ErrorCategory.INVALID_REQUEST.value
            }

        return {
            "status": "valid",
            "client_id": client_id,
            "report_type": report_type,
            "validation_timestamp": "2024-06-22T00:00:00Z"
        }
