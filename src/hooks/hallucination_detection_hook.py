"""Hook: Hallucination detection - prevent agent confabulation."""

import json
import re
from typing import Dict, Any, Tuple, List
from src.utils.data_loader import DataLoader
from src.tools.error_categories import HallucinationDetectedError


class HallucinationDetectionHook:
    """Detects and prevents agent hallucinations (false claims)."""

    def __init__(self):
        self.data = DataLoader()

    def extract_claims_about_client_data(self, response_text: str) -> List[Dict[str, str]]:
        """
        Extract claims about client data from response text.

        Returns list of (claim, type) tuples.
        """
        claims = []

        balance_pattern = r"balance[s]?\s+(?:of|is)?\s+(?:\$)?(\d+(?:,\d+)*)"
        for match in re.finditer(balance_pattern, response_text, re.IGNORECASE):
            claims.append({
                "claim": f"balance: ${match.group(1)}",
                "type": "balance",
                "value": match.group(1)
            })

        credit_pattern = r"credit\s+limit[s]?\s+(?:of|is)?\s+(?:\$)?(\d+(?:,\d+)*)"
        for match in re.finditer(credit_pattern, response_text, re.IGNORECASE):
            claims.append({
                "claim": f"credit_limit: ${match.group(1)}",
                "type": "credit_limit",
                "value": match.group(1)
            })

        status_pattern = r"account\s+status[:]?\s+(\w+)"
        for match in re.finditer(status_pattern, response_text, re.IGNORECASE):
            claims.append({
                "claim": f"account_status: {match.group(1)}",
                "type": "account_status",
                "value": match.group(1).lower()
            })

        return claims

    def verify_client_claims(self, client_id: str, claims: List[Dict[str, str]]) -> Tuple[bool, List[Dict[str, Any]]]:
        """
        Verify claims against actual client data.

        Returns (all_valid, verification_results)
        """
        client = self.data.get_client(client_id)
        if not client:
            return False, [{"claim": f"Client {client_id} exists", "valid": False, "reason": "Client not found"}]

        verification_results = []
        all_valid = True

        for claim in claims:
            if claim["type"] == "balance":
                actual_balance = str(client.get("current_balance", ""))
                claim_value = claim["value"].replace(",", "")
                is_match = actual_balance == claim_value
                verification_results.append({
                    "claim": claim["claim"],
                    "valid": is_match,
                    "actual": f"${actual_balance}",
                    "reason": "OK" if is_match else f"Mismatch: actual is ${actual_balance}"
                })
                all_valid = all_valid and is_match

            elif claim["type"] == "credit_limit":
                actual_limit = str(client.get("credit_limit", ""))
                claim_value = claim["value"].replace(",", "")
                is_match = actual_limit == claim_value
                verification_results.append({
                    "claim": claim["claim"],
                    "valid": is_match,
                    "actual": f"${actual_limit}",
                    "reason": "OK" if is_match else f"Mismatch: actual is ${actual_limit}"
                })
                all_valid = all_valid and is_match

            elif claim["type"] == "account_status":
                actual_status = client.get("account_status", "").lower()
                is_match = actual_status == claim["value"]
                verification_results.append({
                    "claim": claim["claim"],
                    "valid": is_match,
                    "actual": actual_status,
                    "reason": "OK" if is_match else f"Mismatch: actual is {actual_status}"
                })
                all_valid = all_valid and is_match

        return all_valid, verification_results

    def check_response_for_hallucinations(self, client_id: str, response_text: str) -> Dict[str, Any]:
        """
        Check if response contains hallucinations.

        Returns verification result.
        """
        claims = self.extract_claims_about_client_data(response_text)
        if not claims:
            return {
                "status": "no_verifiable_claims",
                "hallucination_detected": False,
                "message": "No verifiable client data claims found in response"
            }

        all_valid, verification_results = self.verify_client_claims(client_id, claims)

        return {
            "status": "verified" if all_valid else "hallucination_detected",
            "hallucination_detected": not all_valid,
            "claims_checked": len(claims),
            "verification_results": verification_results,
            "client_id": client_id
        }
