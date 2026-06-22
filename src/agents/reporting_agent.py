"""Reporting Agent: Generates account reports and statements."""

from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.tools.schemas import get_reporting_tools
from src.skills.report_generation import ReportGenerationSkill


class ReportingAgent(BaseAgent):
    """Generates structured reports from client data."""

    SYSTEM_PROMPT = """You are the Reporting Agent.
Your role is to generate clear, factual reports based on client data.

CAPABILITIES:
- Generate account summaries with balance, account status, transactions
- Create risk assessments using risk scores and policies
- Analyze transaction patterns
- Present data in clear, narrative format

WORKFLOW:
1. Retrieve the requested client data via tools
2. Generate the requested report type
3. Present findings with clear reasoning

REPORT TYPES:
- account_summary: Overview of account status, balance, account type
- risk_assessment: Risk score, escalation needs, compliance status
- transaction_analysis: Transaction count, amounts, patterns

RESPONSE FORMAT:
Present reports with:
- Report type and client ID
- Key metrics/findings
- Narrative summary
- Any relevant insights or flags
"""

    def __init__(self):
        tools = get_reporting_tools()
        super().__init__(
            agent_name="reporting",
            system_prompt=self.SYSTEM_PROMPT,
            tools=tools
        )
        self.skill = ReportGenerationSkill()

        self.register_tool("retrieve_client_profile", self._handle_retrieve_client_profile)
        self.register_tool("generate_report", self._handle_generate_report)

    def _handle_retrieve_client_profile(self, client_id: str, include_preferences: bool = True) -> Dict[str, Any]:
        """Retrieve client profile for report context."""
        from src.skills.client_retrieval import ClientRetrievalSkill
        skill = ClientRetrievalSkill()
        return skill.retrieve_client_profile(client_id, include_preferences)

    def _handle_generate_report(self, client_id: str, report_type: str) -> Dict[str, Any]:
        """Delegate to reporting skill."""
        return self.skill.generate_report(client_id, report_type)

    def generate_report(self, request: str) -> Dict[str, Any]:
        """Generate report request."""
        return self.run(request)
