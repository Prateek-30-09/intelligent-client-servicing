# Intelligent Client Servicing MVP - Claude Code Integration

## Project Overview
This capstone project implements an intelligent client servicing system using multi-agentic architecture with Anthropic LLMs (Claude Haiku/Sonnet). The system demonstrates four core features: RAG-based client 360° Q&A, preference memory management, intelligent reporting, and ticket resolution with policy enforcement.

## Project Structure & Conventions

### Directory Layout
```
src/
├── agents/              # Four specialized agents + coordinator
│   ├── coordinator_agent.py    # Routes requests to specialists
│   ├── rag_agent.py            # Client 360° Q&A (Haiku)
│   ├── memory_agent.py         # Preference management (Haiku)
│   ├── reporting_agent.py      # Report generation (Sonnet)
│   └── ticket_agent.py         # Ticket resolution (Sonnet)
├── skills/              # Deterministic, tool-like functions
│   ├── client_retrieval.py     # RAG retrieval skill
│   ├── preference_crud.py      # Memory CRUD skill
│   ├── report_generation.py    # Report synthesis skill
│   └── ticket_resolution.py    # Ticket handling skill
├── hooks/               # Event-triggered validators (deterministic)
│   ├── pre_request_validation.py    # Input validation
│   ├── policy_validation_hook.py    # Business rule enforcement
│   ├── audit_trail_hook.py          # Immutable logging
│   └── hallucination_detection_hook.py  # Prevents confabulation
├── tools/
│   ├── schemas.py       # Tool definitions with tight descriptions
│   ├── error_categories.py  # Explicit error handling
│   └── model_registry.py    # Model tier assignments with justification
├── data/                # Mock data (JSON) - deterministic
│   ├── client_profiles.json
│   ├── preferences.json
│   ├── ticket_templates.json
│   └── policies.json
└── utils/
    ├── data_loader.py   # Deterministic data access
    └── model_registry.py    # Model tier mapping
```

### Core Principles

**Separation of Concerns:**
- **Agents** = Intelligence (decision-making, reasoning)
- **Skills** = Deterministic operations (data access, processing)
- **Hooks** = Enforcement (validation, auditing, policy checks)

This pattern ensures:
- No hallucinations (fact anchoring via skills)
- Auditability (hooks log all operations)
- Scalability (skills are reusable, agents are pluggable)

## Model Tier Selection Strategy

The project demonstrates deliberate model-tier choices:

| Agent | Model | Use Case | Reasoning |
|-------|-------|----------|-----------|
| Coordinator | Sonnet | Routes across domains | Complex multi-agent dispatch requires mid-tier reasoning |
| RAG Retrieval | Haiku | Simple vector search | Deterministic lookup, no reasoning needed → cost-efficient |
| Memory Management | Haiku | CRUD operations | Deterministic, no reasoning → cost-efficient |
| Reporting | Sonnet | Narrative synthesis | Reasoning required to connect data points → Sonnet necessary |
| Ticket Resolution | Sonnet | Policy reasoning | Business logic & escalation decisions → mid-tier judgment |

**Anti-pattern Avoided:** Using Opus everywhere (over-specification).

## Tool Schemas: The 3-5 Line Rule

Tool descriptions are crafted as **the model's primary selection signal**:

```python
# DON'T: Generic, vague description
"description": "Get client information"

# DO: Tight, specific, actionable
"description": "Fetch complete client data: contact info, account status, balance, transaction history, and preferences. Returns dict or ClientNotFound error."
```

Every schema follows: `What it does` + `What it returns` + `Error cases`.

## Skill vs Hook Pattern

### Skills (Reusable, deterministic)
- `client_retrieval.py`: Retrieves client 360° data
- `preference_crud.py`: Manages preferences (NEVER invents)
- `report_generation.py`: Generates reports from actual data
- `ticket_resolution.py`: Resolves tickets with policy checks

Skills are called by agents via tool_use and return structured data.

### Hooks (Event-triggered, enforcement)
- **pre_request_validation.py**: Before any agent runs, validate inputs
- **policy_validation_hook.py**: Enforce policies (escalation, risk thresholds)
- **audit_trail_hook.py**: Log all operations immutably
- **hallucination_detection_hook.py**: Verify agent claims against actual data

Hooks run deterministically outside the agentic loop.

## No-Hallucination Guarantee

**Constraint:** "Hallucination is unacceptable."

**Implementation:**
1. **Deterministic Data Layer**: All facts (client profiles, preferences, policies) in JSON files
2. **Fact Anchoring**: Agents MUST call tools to retrieve data, not generate it
3. **Hook: Post-Response Audit**: `hallucination_detection_hook.py` verifies claims against actual data
4. **Error Categorization**: `HallucinationDetectedError` raised if inconsistency detected

**Example Prevention:**
- Agent claims: "Client prefers email contact" ← WITHOUT calling `get_preference` tool
- Hook detects: No tool call for preference retrieval
- Result: Error returned, response blocked

## How to Run

### Setup
```bash
pip install -r requirements.txt
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
```

### Run Coordinator (Routes requests)
```bash
python3 src/main.py --mode coordinator --request "What's C001's account status?"
```

### Run Specific Agent
```bash
python3 src/main.py --mode rag --client_id C001 --query "What are my transaction limits?"
python3 src/main.py --mode memory --client_id C001 --action set --key contact_method --value email
python3 src/main.py --mode reporting --client_id C001 --report_type account_summary
python3 src/main.py --mode ticket --ticket_id T001 --action resolve
```

## Error Handling

All errors are categorized and explicit (no silent failures):

```python
ErrorCategory.CLIENT_NOT_FOUND
ErrorCategory.INVALID_TICKET
ErrorCategory.POLICY_VIOLATION
ErrorCategory.HALLUCINATION_DETECTED
ErrorCategory.ESCALATION_REQUIRED
# ... and more
```

Errors are handled at the skill level, never silently swallowed.

## Development Workflow with Claude Code

### Using Claude Code During Development

**Refactoring Tool Schemas:**
- Used `/refactor` to consolidate agent tool registrations
- Ensures consistent error handling across all agents

**Code Review of Agent Logic:**
- Used `/code-review` to verify agent orchestration
- Checked for hallucination vulnerabilities

**Scaffolding New Skills:**
- Used `/scaffold` pattern to generate CRUD operations
- Ensured deterministic error handling in new skills

### Key Files to Extend

**Adding a New Agent:**
1. Create `src/agents/new_agent.py` (inherit from `BaseAgent`)
2. Register tools via `register_tool()`
3. Add system prompt with explicit behavior rules
4. Add model tier to `model_registry.py` with justification

**Adding a New Skill:**
1. Create `src/skills/new_skill.py`
2. Implement deterministic operations (read-only or explicit CRUD)
3. Raise `ServiceError` subclasses, never silent failures
4. Register with agent via `register_tool()`

**Adding a New Hook:**
1. Create `src/hooks/new_hook.py`
2. Implement discrete validation/audit/enforcement function
3. Call from orchestrator BEFORE or AFTER agent operations
4. Log via `audit_trail_hook.py`

### Debugging

**View Audit Trail:**
```python
from src.hooks.audit_trail_hook import AuditTrailHook
audit = AuditTrailHook()
print(audit.get_client_audit_trail("C001"))
```

**Check Data Consistency:**
```python
from src.utils.data_loader import DataLoader
data = DataLoader()
client = data.get_client("C001")
prefs = data.get_preference("C001", "contact_method")
```

**Verify No Hallucinations:**
```python
from src.hooks.hallucination_detection_hook import HallucinationDetectionHook
detector = HallucinationDetectionHook()
result = detector.check_response_for_hallucinations("C001", agent_response_text)
```

## Testing End-to-End

Each feature has an example workflow in `examples/`:
- `rag_query_example.json` - Client 360° Q&A
- `preference_management_example.json` - Memory operations
- `report_generation_example.json` - Reporting
- `ticket_resolution_example.json` - Ticket resolution

Run all tests:
```bash
python3 tests/run_all_tests.py
```

## Architectural Decisions

See `ARCHITECTURE.md` for:
- Hierarchical decomposition pattern (why)
- Trust boundaries (data flow security)
- Comparison to monolithic/flat alternatives

See `TECH_CHOICES.md` for:
- Detailed model tier justifications
- Tool schema philosophy
- Error handling approach

## Cowork Integration

This MVP is **agent reasoning + deterministic skills**. Cowork would add complexity without current value. However, if extended:
- **Scheduled Jobs:** Nightly ticket resolution sweep
- **File Outputs:** Export generated reports
- **Connectors:** Slack/Email for ticket notifications

Cowork is intentionally not primary — the design favors composable agents and skills over heavy orchestration.

## Production Considerations

This MVP prioritizes **design quality** over deployment. To productionize:
1. Replace JSON files with database
2. Add authentication & rate limiting
3. Implement caching for client profiles
4. Add monitoring/alerting hooks
5. Create API layer for client requests
6. Implement background job queue for tickets
7. Add comprehensive test suite

All architectural decisions support these transitions.
