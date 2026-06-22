#!/bin/bash
# Slash command: Test specific agent with sample data

AGENT=${1:-"coordinator"}
CLIENT_ID=${2:-"C001"}

echo "Testing $AGENT agent..."

case $AGENT in
  "coordinator")
    python3 src/main.py --mode coordinator --request "What is the account status for C001?"
    ;;
  "rag")
    python3 src/main.py --mode rag --client_id "$CLIENT_ID" --query "What is my credit limit?"
    ;;
  "memory")
    python3 src/main.py --mode memory --client_id "$CLIENT_ID" --action get --key contact_method
    ;;
  "reporting")
    python3 src/main.py --mode reporting --client_id "$CLIENT_ID" --report_type account_summary
    ;;
  "ticket")
    python3 src/main.py --mode ticket --ticket_id T001
    ;;
  *)
    echo "Unknown agent: $AGENT"
    echo "Valid agents: coordinator, rag, memory, reporting, ticket"
    exit 1
    ;;
esac
