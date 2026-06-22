"""Model tier selection with documented reasoning."""

from enum import Enum


class ModelTier(Enum):
    HAIKU = "claude-3-5-haiku-20241022"
    SONNET = "claude-3-5-sonnet-20241022"
    OPUS = "claude-3-opus-20250219"


MODEL_TIER_SELECTION = {
    "coordinator": {
        "model": ModelTier.SONNET,
        "reasoning": "Complex routing logic across all domains requires mid-tier reasoning. Haiku insufficient for multi-agent dispatch decisions."
    },
    "rag_retrieval": {
        "model": ModelTier.HAIKU,
        "reasoning": "Vector search + context assembly is deterministic lookup, not reasoning. Haiku optimal for cost-efficiency."
    },
    "memory_management": {
        "model": ModelTier.HAIKU,
        "reasoning": "CRUD operations are deterministic, no reasoning needed. Haiku sufficient and cost-efficient."
    },
    "reporting": {
        "model": ModelTier.SONNET,
        "reasoning": "Narrative synthesis requires reasoning to connect data points into coherent report. Sonnet necessary."
    },
    "ticket_resolution": {
        "model": ModelTier.SONNET,
        "reasoning": "Policy reasoning and escalation decisions require mid-tier judgment. Sonnet appropriate for business logic."
    }
}


def get_model_for_agent(agent_name: str) -> ModelTier:
    """Get model tier for specific agent with documented justification."""
    if agent_name not in MODEL_TIER_SELECTION:
        raise ValueError(f"Unknown agent: {agent_name}")
    return MODEL_TIER_SELECTION[agent_name]["model"]


def get_model_reasoning(agent_name: str) -> str:
    """Get justification for model choice."""
    if agent_name not in MODEL_TIER_SELECTION:
        return "Unknown agent"
    return MODEL_TIER_SELECTION[agent_name]["reasoning"]


def get_all_model_assignments() -> dict:
    """Return all model assignments with reasoning (for documentation)."""
    return {
        name: {
            "model": config["model"].value,
            "reasoning": config["reasoning"]
        }
        for name, config in MODEL_TIER_SELECTION.items()
    }
