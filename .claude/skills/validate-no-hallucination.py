#!/usr/bin/env python3
"""
Claude Code Skill: Validate agent response for hallucinations.

Usage:
    claude /validate-no-hallucination

This skill checks an agent response against actual data to ensure no false claims.
"""

import json
from src.hooks.hallucination_detection_hook import HallucinationDetectionHook
from src.utils.data_loader import DataLoader

def validate_agent_response(client_id: str, response_text: str) -> dict:
    """
    Validate that agent response contains no hallucinations.

    Args:
        client_id: Client being queried
        response_text: Agent's response text

    Returns:
        Validation result with hallucination detection status
    """
    detector = HallucinationDetectionHook()
    result = detector.check_response_for_hallucinations(client_id, response_text)

    return {
        "status": "success",
        "hallucination_detected": result.get("hallucination_detected", False),
        "claims_verified": result.get("claims_checked", 0),
        "verification_results": result.get("verification_results", []),
        "recommendation": "SAFE" if not result.get("hallucination_detected") else "BLOCKED"
    }

def main():
    """Interactive validation mode."""
    data = DataLoader()
    print("Available clients:", list(data.get_all_clients().keys()))

    client_id = input("Enter client ID: ")
    response = input("Enter agent response to validate: ")

    result = validate_agent_response(client_id, response)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
