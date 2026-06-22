"""Main entry point for Intelligent Client Servicing MVP."""

import os
import json
import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

from src.agents.coordinator_agent import CoordinatorAgent
from src.agents.rag_agent import RAGAgent
from src.agents.memory_agent import MemoryAgent
from src.agents.reporting_agent import ReportingAgent
from src.agents.ticket_agent import TicketAgent

from src.hooks.pre_request_validation import PreRequestValidationHook
from src.hooks.hallucination_detection_hook import HallucinationDetectionHook
from src.hooks.audit_trail_hook import AuditTrailHook

load_dotenv()

def run_coordinator_mode(request: str):
    """Route through coordinator."""
    print(f"\n[COORDINATOR MODE] Processing: {request}")

    hook = PreRequestValidationHook()
    audit = AuditTrailHook()

    agent = CoordinatorAgent()
    result = agent.route_request(request)

    print(json.dumps(result, indent=2))
    return result

def run_rag_mode(client_id: str, query: str):
    """RAG agent mode."""
    print(f"\n[RAG MODE] Client: {client_id}, Query: {query}")

    hook = PreRequestValidationHook()
    validation = hook.pre_process_rag_request(client_id, query)

    if validation["status"] != "valid":
        print(f"Validation failed: {validation['error']}")
        return validation

    agent = RAGAgent()
    result = agent.answer_client_question(f"{query} (Client: {client_id})")

    print("\n[RAG RESULT]")
    print(json.dumps(result, indent=2))

    return result

def run_memory_mode(client_id: str, action: str, key: str = None, value: str = None):
    """Memory agent mode."""
    print(f"\n[MEMORY MODE] Client: {client_id}, Action: {action}")

    hook = PreRequestValidationHook()
    validation = hook.pre_process_preference_request(client_id, action)

    if validation["status"] != "valid":
        print(f"Validation failed: {validation['error']}")
        return validation

    agent = MemoryAgent()

    if action == "set":
        request = f"Set preference for client {client_id}: {key} = {value}"
    elif action == "get":
        request = f"Get preference for client {client_id}: {key}"
    else:
        request = f"List all preferences for client {client_id}"

    result = agent.manage_preference(request)

    print("\n[MEMORY RESULT]")
    print(json.dumps(result, indent=2))

    return result

def run_reporting_mode(client_id: str, report_type: str):
    """Reporting agent mode."""
    print(f"\n[REPORTING MODE] Client: {client_id}, Report: {report_type}")

    hook = PreRequestValidationHook()
    validation = hook.pre_process_report_request(client_id, report_type)

    if validation["status"] != "valid":
        print(f"Validation failed: {validation['error']}")
        return validation

    agent = ReportingAgent()
    request = f"Generate {report_type} report for client {client_id}"
    result = agent.generate_report(request)

    print("\n[REPORT RESULT]")
    print(json.dumps(result, indent=2))

    return result

def run_ticket_mode(ticket_id: str):
    """Ticket resolution mode."""
    print(f"\n[TICKET MODE] Ticket: {ticket_id}")

    hook = PreRequestValidationHook()
    validation = hook.pre_process_ticket_request(ticket_id)

    if validation["status"] != "valid":
        print(f"Validation failed: {validation['error']}")
        return validation

    agent = TicketAgent()
    request = f"Process and resolve ticket {ticket_id}"
    result = agent.resolve_ticket(request)

    print("\n[TICKET RESULT]")
    print(json.dumps(result, indent=2))

    return result

def main():
    parser = argparse.ArgumentParser(description="Intelligent Client Servicing MVP")

    parser.add_argument("--mode", type=str, default="coordinator",
                       choices=["coordinator", "rag", "memory", "reporting", "ticket"],
                       help="Operation mode")
    parser.add_argument("--request", type=str, help="Coordinator request")
    parser.add_argument("--client_id", type=str, help="Client ID")
    parser.add_argument("--query", type=str, help="RAG query")
    parser.add_argument("--action", type=str, help="Memory action (set/get/list)")
    parser.add_argument("--key", type=str, help="Preference key")
    parser.add_argument("--value", type=str, help="Preference value")
    parser.add_argument("--report_type", type=str, help="Report type")
    parser.add_argument("--ticket_id", type=str, help="Ticket ID")

    args = parser.parse_args()

    try:
        if args.mode == "coordinator":
            if not args.request:
                print("Error: --request required for coordinator mode")
                sys.exit(1)
            run_coordinator_mode(args.request)

        elif args.mode == "rag":
            if not args.client_id or not args.query:
                print("Error: --client_id and --query required for RAG mode")
                sys.exit(1)
            run_rag_mode(args.client_id, args.query)

        elif args.mode == "memory":
            if not args.client_id or not args.action:
                print("Error: --client_id and --action required for memory mode")
                sys.exit(1)
            run_memory_mode(args.client_id, args.action, args.key, args.value)

        elif args.mode == "reporting":
            if not args.client_id or not args.report_type:
                print("Error: --client_id and --report_type required for reporting mode")
                sys.exit(1)
            run_reporting_mode(args.client_id, args.report_type)

        elif args.mode == "ticket":
            if not args.ticket_id:
                print("Error: --ticket_id required for ticket mode")
                sys.exit(1)
            run_ticket_mode(args.ticket_id)

    except Exception as e:
        print(f"\n[ERROR] {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
