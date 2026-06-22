"""Base agent class with Anthropic LLM integration."""

import json
from typing import Any, Dict, List, Optional, Callable
from anthropic import Anthropic
from src.utils.model_registry import get_model_for_agent, get_model_reasoning
from src.tools.error_categories import ServiceError, handle_service_error


class BaseAgent:
    """Base agent using Anthropic Claude with tool calling."""

    def __init__(self, agent_name: str, system_prompt: str, tools: List[Dict[str, Any]]):
        self.agent_name = agent_name
        self.system_prompt = system_prompt
        self.tools = tools
        self.model = get_model_for_agent(agent_name)
        self.client = Anthropic()
        self.tool_registry: Dict[str, Callable] = {}

    def register_tool(self, tool_name: str, handler: Callable) -> None:
        """Register handler for tool calls."""
        self.tool_registry[tool_name] = handler

    def _format_tools(self) -> List[Dict[str, Any]]:
        """Format tools for Anthropic API."""
        return [
            {
                "name": tool["name"],
                "description": tool["description"],
                "input_schema": {
                    "type": "object",
                    "properties": tool["parameters"]["properties"],
                    "required": tool["parameters"].get("required", [])
                }
            }
            for tool in self.tools
        ]

    def _call_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> str:
        """Execute tool handler and return result as string."""
        if tool_name not in self.tool_registry:
            return json.dumps({
                "error": f"Unknown tool: {tool_name}",
                "available_tools": list(self.tool_registry.keys())
            })

        try:
            handler = self.tool_registry[tool_name]
            result = handler(**tool_input)
            if isinstance(result, dict):
                result = json.dumps(result)
            return str(result)
        except ServiceError as e:
            return json.dumps(e.to_dict())
        except Exception as e:
            return json.dumps({
                "error": str(type(e).__name__),
                "message": str(e)
            })

    def run(self, user_message: str, max_iterations: int = 10) -> Dict[str, Any]:
        """
        Run agent with agentic loop until tool use completes or max iterations.

        Args:
            user_message: Input prompt
            max_iterations: Max tool calls to prevent infinite loops

        Returns:
            Final response dict
        """
        messages = [{"role": "user", "content": user_message}]
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            response = self.client.messages.create(
                model=self.model.value,
                max_tokens=1024,
                system=self.system_prompt,
                tools=self._format_tools(),
                messages=messages
            )

            if response.stop_reason == "tool_use":
                msgs = []
                for block in response.content:
                    if block.type == "tool_use":
                        tool_result = self._call_tool(block.name, block.input)
                        msgs.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": tool_result
                        })
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": msgs})

            elif response.stop_reason == "end_turn":
                text_blocks = [b.text for b in response.content if hasattr(b, 'text')]
                return {
                    "status": "success",
                    "agent": self.agent_name,
                    "response": "\n".join(text_blocks),
                    "iterations": iteration,
                    "model": self.model.value,
                    "model_reasoning": get_model_reasoning(self.agent_name)
                }
            else:
                return {
                    "status": "error",
                    "agent": self.agent_name,
                    "error": f"Unexpected stop reason: {response.stop_reason}",
                    "iterations": iteration
                }

        return {
            "status": "error",
            "agent": self.agent_name,
            "error": "Max iterations reached",
            "iterations": iteration
        }
