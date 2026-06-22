"""Hook: Audit trail logging - immutable record of all operations."""

import json
from datetime import datetime
from typing import Dict, Any
from pathlib import Path


class AuditTrailHook:
    """Logs all operations for compliance and debugging."""

    AUDIT_LOG_FILE = Path(__file__).parent.parent / "logs" / "audit_trail.jsonl"

    def __init__(self):
        self.AUDIT_LOG_FILE.parent.mkdir(exist_ok=True)

    def log_operation(self, operation_type: str, client_id: str, details: Dict[str, Any]) -> Dict[str, Any]:
        """
        Log an operation to audit trail.

        Args:
            operation_type: Type of operation (rag_query, preference_set, ticket_resolved, report_generated)
            client_id: Client involved
            details: Additional context

        Returns:
            Audit entry
        """
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "operation_type": operation_type,
            "client_id": client_id,
            "details": details,
            "audit_id": self._generate_audit_id()
        }

        with open(self.AUDIT_LOG_FILE, 'a') as f:
            f.write(json.dumps(audit_entry) + "\n")

        return audit_entry

    def log_agent_action(self, agent_name: str, client_id: str, action: str, result: str) -> Dict[str, Any]:
        """Log an agent action."""
        return self.log_operation(
            operation_type=f"agent_{agent_name}",
            client_id=client_id,
            details={
                "agent": agent_name,
                "action": action,
                "result": result
            }
        )

    def log_policy_enforcement(self, client_id: str, policy_name: str, decision: str, reason: str) -> Dict[str, Any]:
        """Log policy enforcement decision."""
        return self.log_operation(
            operation_type="policy_enforcement",
            client_id=client_id,
            details={
                "policy": policy_name,
                "decision": decision,
                "reason": reason
            }
        )

    def log_error(self, error_type: str, client_id: str, message: str, context: Dict = None) -> Dict[str, Any]:
        """Log an error occurrence."""
        return self.log_operation(
            operation_type=f"error_{error_type}",
            client_id=client_id,
            details={
                "error_type": error_type,
                "message": message,
                "context": context or {}
            }
        )

    @staticmethod
    def _generate_audit_id() -> str:
        """Generate unique audit ID."""
        import uuid
        return f"audit_{str(uuid.uuid4())[:8]}"

    def get_client_audit_trail(self, client_id: str) -> list:
        """Retrieve all operations for a client."""
        entries = []
        if not self.AUDIT_LOG_FILE.exists():
            return entries

        with open(self.AUDIT_LOG_FILE, 'r') as f:
            for line in f:
                if line.strip():
                    entry = json.loads(line)
                    if entry.get("client_id") == client_id:
                        entries.append(entry)

        return entries
