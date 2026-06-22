"""Tool schemas for agent coordination. Tight, 3-5 line descriptions."""

TOOL_SCHEMAS = {
    "retrieve_client_profile": {
        "name": "retrieve_client_profile",
        "description": "Fetch complete client data: contact info, account status, balance, transaction history, and preferences. Returns dict or ClientNotFound error.",
        "parameters": {
            "type": "object",
            "properties": {
                "client_id": {
                    "type": "string",
                    "description": "Unique client identifier (e.g., 'C001')"
                },
                "include_preferences": {
                    "type": "boolean",
                    "description": "If true, attach stored preferences to profile"
                }
            },
            "required": ["client_id"]
        }
    },

    "set_preference": {
        "name": "set_preference",
        "description": "Store or update client preference. Keys: contact_method, notification_frequency, statement_format, auto_pay_enabled, risk_tolerance. Returns success or PreferenceNotSetError.",
        "parameters": {
            "type": "object",
            "properties": {
                "client_id": {
                    "type": "string",
                    "description": "Target client ID"
                },
                "preference_key": {
                    "type": "string",
                    "description": "Preference name to set"
                },
                "preference_value": {
                    "type": ["string", "boolean", "number"],
                    "description": "New value for preference"
                }
            },
            "required": ["client_id", "preference_key", "preference_value"]
        }
    },

    "get_preference": {
        "name": "get_preference",
        "description": "Retrieve single client preference. Returns value or default if not set, never invents values.",
        "parameters": {
            "type": "object",
            "properties": {
                "client_id": {
                    "type": "string",
                    "description": "Target client ID"
                },
                "preference_key": {
                    "type": "string",
                    "description": "Preference name to retrieve"
                }
            },
            "required": ["client_id", "preference_key"]
        }
    },

    "get_ticket": {
        "name": "get_ticket",
        "description": "Retrieve ticket details: ID, client, category, issue, status, priority. Returns ticket dict or InvalidTicketError if not found.",
        "parameters": {
            "type": "object",
            "properties": {
                "ticket_id": {
                    "type": "string",
                    "description": "Ticket identifier (e.g., 'T001')"
                }
            },
            "required": ["ticket_id"]
        }
    },

    "resolve_ticket": {
        "name": "resolve_ticket",
        "description": "Mark ticket resolved with action taken. Validates against policies, escalates if needed. Returns resolution status or EscalationRequiredError.",
        "parameters": {
            "type": "object",
            "properties": {
                "ticket_id": {
                    "type": "string",
                    "description": "Ticket to resolve"
                },
                "resolution_action": {
                    "type": "string",
                    "description": "Action taken (e.g., 'refund', 'reset_password', 'review_request')"
                },
                "details": {
                    "type": "object",
                    "description": "Additional resolution details"
                }
            },
            "required": ["ticket_id", "resolution_action"]
        }
    },

    "generate_report": {
        "name": "generate_report",
        "description": "Synthesize client data into narrative report. Types: account_summary, risk_assessment, transaction_analysis. Returns structured report or InvalidRequestError.",
        "parameters": {
            "type": "object",
            "properties": {
                "client_id": {
                    "type": "string",
                    "description": "Target client"
                },
                "report_type": {
                    "type": "string",
                    "description": "Report type: account_summary, risk_assessment, transaction_analysis"
                }
            },
            "required": ["client_id", "report_type"]
        }
    },

    "validate_policy_compliance": {
        "name": "validate_policy_compliance",
        "description": "Check if action complies with business policies (escalation rules, risk thresholds). Returns compliance status or PolicyViolationError.",
        "parameters": {
            "type": "object",
            "properties": {
                "client_id": {
                    "type": "string",
                    "description": "Client for compliance check"
                },
                "action_type": {
                    "type": "string",
                    "description": "Action being proposed (e.g., 'ticket_resolution', 'credit_adjustment')"
                },
                "amount_involved": {
                    "type": "number",
                    "description": "If applicable, amount involved in action"
                }
            },
            "required": ["client_id", "action_type"]
        }
    }
}


def get_coordinator_tools() -> list:
    """Return tools available to coordinator agent."""
    return [
        TOOL_SCHEMAS["retrieve_client_profile"],
        TOOL_SCHEMAS["validate_policy_compliance"]
    ]


def get_rag_tools() -> list:
    """Return tools available to RAG retrieval agent."""
    return [
        TOOL_SCHEMAS["retrieve_client_profile"],
        TOOL_SCHEMAS["get_preference"]
    ]


def get_memory_tools() -> list:
    """Return tools available to memory management agent."""
    return [
        TOOL_SCHEMAS["set_preference"],
        TOOL_SCHEMAS["get_preference"]
    ]


def get_reporting_tools() -> list:
    """Return tools available to reporting agent."""
    return [
        TOOL_SCHEMAS["retrieve_client_profile"],
        TOOL_SCHEMAS["generate_report"]
    ]


def get_ticket_tools() -> list:
    """Return tools available to ticket resolution agent."""
    return [
        TOOL_SCHEMAS["get_ticket"],
        TOOL_SCHEMAS["resolve_ticket"],
        TOOL_SCHEMAS["validate_policy_compliance"],
        TOOL_SCHEMAS["retrieve_client_profile"]
    ]
