"""Reporting skill: Synthesize client data into narratives."""

from typing import Dict, Any
from src.utils.data_loader import DataLoader
from src.tools.error_categories import ClientNotFoundError, InvalidRequestError


class ReportGenerationSkill:
    """Generate structured reports from deterministic client data."""

    def __init__(self):
        self.data = DataLoader()

    def generate_account_summary(self, client_id: str) -> Dict[str, Any]:
        """Generate account summary report with facts from stored data."""
        profile = self.data.get_client(client_id)
        if not profile:
            raise ClientNotFoundError(client_id)

        return {
            "report_type": "account_summary",
            "client_id": client_id,
            "client_name": profile["name"],
            "account_status": profile["account_status"],
            "account_type": profile["account_type"],
            "credit_limit": profile["credit_limit"],
            "current_balance": profile["current_balance"],
            "balance_percentage": round((profile["current_balance"] / profile["credit_limit"]) * 100, 1),
            "recent_transactions": len(profile.get("transaction_history", [])),
            "created_date": profile["created_date"],
            "narrative": f"Account {client_id} ({profile['name']}) is {profile['account_status']} with ${profile['current_balance']:,} balance ({round((profile['current_balance'] / profile['credit_limit']) * 100, 1)}% of limit)"
        }

    def generate_risk_assessment(self, client_id: str) -> Dict[str, Any]:
        """Generate risk assessment based on policy thresholds."""
        profile = self.data.get_client(client_id)
        if not profile:
            raise ClientNotFoundError(client_id)

        risk_score = profile.get("risk_score", 0)
        policies = self.data.get_policy("escalation")
        high_risk_threshold = policies["high_risk_score"]

        risk_level = "low" if risk_score < 50 else "medium" if risk_score < 80 else "high"
        requires_escalation = risk_score >= high_risk_threshold

        return {
            "report_type": "risk_assessment",
            "client_id": client_id,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "account_status": profile["account_status"],
            "requires_escalation": requires_escalation,
            "narrative": f"Risk assessment for {client_id}: Score {risk_score}/100 ({risk_level}). {'Escalation recommended.' if requires_escalation else 'Standard processing.'}"
        }

    def generate_transaction_analysis(self, client_id: str) -> Dict[str, Any]:
        """Analyze transaction patterns."""
        profile = self.data.get_client(client_id)
        if not profile:
            raise ClientNotFoundError(client_id)

        transactions = profile.get("transaction_history", [])
        total_amount = sum(t["amount"] for t in transactions)
        avg_amount = total_amount / len(transactions) if transactions else 0

        return {
            "report_type": "transaction_analysis",
            "client_id": client_id,
            "transaction_count": len(transactions),
            "total_amount": total_amount,
            "average_transaction": round(avg_amount, 2),
            "recent_transaction": transactions[-1] if transactions else None,
            "narrative": f"Client {client_id} has {len(transactions)} transactions totaling ${total_amount:,} (avg: ${avg_amount:.2f})"
        }

    def generate_report(self, client_id: str, report_type: str) -> Dict[str, Any]:
        """Generate report by type."""
        if report_type == "account_summary":
            return self.generate_account_summary(client_id)
        elif report_type == "risk_assessment":
            return self.generate_risk_assessment(client_id)
        elif report_type == "transaction_analysis":
            return self.generate_transaction_analysis(client_id)
        else:
            raise InvalidRequestError(f"Unknown report type: {report_type}")
