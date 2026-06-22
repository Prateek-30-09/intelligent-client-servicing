#!/usr/bin/env python3
"""
Claude Code Hook: Pre-request validation.

This hook runs before any agent processes a request.
It validates:
- Client ID exists
- Ticket ID exists (if applicable)
- Request structure is valid

Ensures agents only process valid requests.
"""

import json
from src.hooks.pre_request_validation import PreRequestValidationHook
from src.utils.data_loader import DataLoader

def validate_request(request_type: str, **kwargs) -> dict:
    """
    Validate incoming request before agent processing.

    Args:
        request_type: Type of request (rag, ticket, preference, report)
        **kwargs: Request parameters (client_id, ticket_id, operation, report_type)

    Returns:
        Validation result
    """
    hook = PreRequestValidationHook()

    if request_type == "rag":
        return hook.pre_process_rag_request(kwargs.get("client_id"), kwargs.get("query"))
    elif request_type == "ticket":
        return hook.pre_process_ticket_request(kwargs.get("ticket_id"))
    elif request_type == "preference":
        return hook.pre_process_preference_request(kwargs.get("client_id"), kwargs.get("operation"))
    elif request_type == "report":
        return hook.pre_process_report_request(kwargs.get("client_id"), kwargs.get("report_type"))
    else:
        return {"status": "error", "error": f"Unknown request type: {request_type}"}

def main():
    """Interactive validation mode."""
    print("Request types: rag, ticket, preference, report")
    request_type = input("Enter request type: ")

    data = DataLoader()
    print(f"\nAvailable clients: {list(data.get_all_clients().keys())}")
    print(f"Available tickets: {list(data.tickets.keys())}")

    kwargs = {}
    if request_type in ["rag", "preference", "report"]:
        kwargs["client_id"] = input("Enter client_id: ")
        if request_type == "rag":
            kwargs["query"] = input("Enter query: ")
        elif request_type == "preference":
            kwargs["operation"] = input("Enter operation (get/set/list): ")
        elif request_type == "report":
            kwargs["report_type"] = input("Enter report_type (account_summary/risk_assessment/transaction_analysis): ")
    elif request_type == "ticket":
        kwargs["ticket_id"] = input("Enter ticket_id: ")

    result = validate_request(request_type, **kwargs)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
