"""RAG Agent: Client 360° intelligent retrieval for Q&A."""

from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.tools.schemas import get_rag_tools
from src.skills.client_retrieval import ClientRetrievalSkill


class RAGAgent(BaseAgent):
    """Retrieves and answers questions about client data."""

    SYSTEM_PROMPT = """You are the RAG (Retrieval-Augmented Generation) Agent.
Your role is to retrieve client data and answer questions intelligently using that data.

CAPABILITIES:
- Retrieve complete client 360° profile including contact, account, transactions, preferences
- Answer questions about specific clients based on retrieved data
- NEVER invent or hallucinate client data - always retrieve it first via tools

KEY RULE: Before answering ANY question about a specific client, ALWAYS:
1. Call retrieve_client_profile with client_id
2. Review the actual data returned
3. Answer based ONLY on that data

RESPONSE FORMAT:
Provide clear, helpful answers based on retrieved data. Always cite the specific data points.

EXAMPLE:
User: "What's the balance for C001?"
You: [Call retrieve_client_profile(C001)] → Returns profile with balance
Response: "Client Alice Johnson (C001) has a current balance of $12,500 against a $50,000 credit limit (25% utilization)."
"""

    def __init__(self):
        tools = get_rag_tools()
        super().__init__(
            agent_name="rag_retrieval",
            system_prompt=self.SYSTEM_PROMPT,
            tools=tools
        )
        self.skill = ClientRetrievalSkill()

        self.register_tool("retrieve_client_profile", self._handle_retrieve_client_profile)
        self.register_tool("get_preference", self._handle_get_preference)

    def _handle_retrieve_client_profile(self, client_id: str, include_preferences: bool = True) -> Dict[str, Any]:
        """Delegate to RAG skill."""
        return self.skill.retrieve_client_profile(client_id, include_preferences)

    def _handle_get_preference(self, client_id: str, preference_key: str) -> Dict[str, Any]:
        """Retrieve specific preference."""
        from src.utils.data_loader import DataLoader
        data = DataLoader()
        value = data.get_preference(client_id, preference_key)
        return {
            "client_id": client_id,
            "preference_key": preference_key,
            "value": value,
            "found": value is not None
        }

    def answer_client_question(self, question: str) -> Dict[str, Any]:
        """Answer question about client data using retrieval."""
        return self.run(question)
