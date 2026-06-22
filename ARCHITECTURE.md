# Intelligent Client Servicing MVP - Architecture Document

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│         Intelligent Client Servicing MVP System             │
└─────────────────────────┬───────────────────────────────────┘
                          │
                ┌─────────▼──────────┐
                │  Coordinator Agent │ (Sonnet - Complex routing)
                │   (Request Router) │
                └─────────┬──────────┘
                          │
          ┌───────────────┼───────────────┬──────────────┐
          │               │               │              │
    ┌─────▼────┐   ┌──────▼──────┐  ┌────▼─────┐  ┌────▼─────┐
    │ RAG Agent │   │Memory Agent │  │Reporting │  │Ticket    │
    │ (Haiku)   │   │ (Haiku)     │  │Agent     │  │Agent     │
    │ Retrieve  │   │ Preferences │  │(Sonnet)  │  │(Sonnet)  │
    └─────┬────┘   └──────┬──────┘  │Reports   │  │Resolve   │
          │               │          └────┬─────┘  └────┬─────┘
          │               │               │              │
    ┌─────┴───────────────┼───────────────┼──────────────┴─────┐
    │                SKILL LAYER (Deterministic)               │
    ├───────────────────────────────────────────────────────────┤
    │  • client_retrieval (RAG lookup)                          │
    │  • preference_crud (Memory CRUD)                          │
    │  • report_generation (Synthesis)                          │
    │  • ticket_resolution (Policy-driven)                      │
    └─────────────────────────┬────────────────────────────────┘
                              │
    ┌─────────────────────────▼────────────────────────────────┐
    │              HOOKS LAYER (Enforcement)                   │
    ├───────────────────────────────────────────────────────────┤
    │  PRE-REQUEST:        Input validation, client existence   │
    │  POLICY:             Escalation checks, risk thresholds   │
    │  AUDIT:              Immutable operation logs              │
    │  HALLUCINATION:      Claim verification vs. data           │
    └─────────────────────────┬────────────────────────────────┘
                              │
    ┌─────────────────────────▼────────────────────────────────┐
    │              DATA LAYER (Deterministic)                  │
    ├───────────────────────────────────────────────────────────┤
    │  client_profiles.json    (3 sample clients)               │
    │  preferences.json         (per-client settings)           │
    │  ticket_templates.json    (support tickets + categories)  │
    │  policies.json            (business rules)                │
    └─────────────────────────────────────────────────────────┘
```

## Hierarchical Multi-Agent Decomposition

### Why Hierarchical?

**Pattern:** One Coordinator + Four Specialists

**Reasoning:**
1. **Clear Separation of Concerns**
   - Coordinator: ONLY routing/dispatch logic
   - Specialists: ONLY their domain expertise
   - No agent needs to understand all 4 domains

2. **Bounded Reasoning per Agent**
   - Each agent has minimal tool set (prevents hallucination confusion)
   - Each agent has focused system prompt (clear instructions)
   - Coordinator acts as "dispatcher" not "monolith"

3. **Testability & Auditability**
   - Each agent can be tested independently
   - Request routing is explicit (traceable)
   - Policy enforcement happens at layers (skills + hooks)

4. **Cost Efficiency**
   - Haiku agents (retrieval, CRUD) keep costs low
   - Sonnet agents (reasoning) only used where needed
   - Monolithic agent would force Sonnet for everything

### Alternative Architectures Considered

#### Alternative 1: Monolithic Agent
```
Single agent handles: RAG + Memory + Reporting + Tickets
+ Simpler implementation
- Too many responsibilities per run
- Harder to implement mixed model tiers (would default to Opus)
- Higher hallucination risk (agent confused about domain boundaries)
- Expensive (can't use Haiku for simple CRUD)
```

**Rejected because:** Violates bounded reasoning principle. Single agent juggling 4 domains = higher confusion/hallucination probability.

#### Alternative 2: Flat Peer Agents
```
Four agents, equal status, no coordinator
+ More autonomy per agent
- Requires complex message passing between agents
- No clear entrypoint for routing
- Harder to enforce policies consistently
- Risk of circular requests or duplicated work
```

**Rejected because:** Adds complexity without benefit. Hierarchical coordinator is simpler.

#### Alternative 3: Sequential Pipeline
```
Request → RAG Agent → Memory Agent → Reporting → Tickets
+ Clear flow
- Forced sequential processing even if not needed
- Can't route to just one specialist
- Unnecessary latency
```

**Rejected because:** User may only need RAG for a query. Sequential forces all agents to run.

### Selected: Hierarchical with Coordinator

**Winner:** Coordinator routes to ONE specialist per request.

```
User: "What's C001's contact preference?"
→ Coordinator routes to Memory Agent (not RAG, not Ticket)
→ Memory Agent calls preference_crud skill
→ Returns answer

User: "Generate account summary for C001"
→ Coordinator routes to Reporting Agent (not Memory, not Ticket)
→ Reporting Agent calls report_generation skill
→ Returns report
```

## Data Flow & Trust Boundaries

### Flow Diagram

```
USER REQUEST
    ↓
[COORDINATOR]  ← Validates incoming request format
    ├─ Determines target agent (RAG/Memory/Reporting/Ticket)
    ├─ Calls pre_request_validation HOOK
    ├─ Routes to specialist
    │
    ├→ [RAG AGENT]
    │     ├─ Calls retrieve_client_profile TOOL
    │     │     └─→ [client_retrieval SKILL]
    │     │           └─→ [DataLoader] → client_profiles.json
    │     └─ Returns answer
    │
    ├→ [MEMORY AGENT]
    │     ├─ Calls set/get_preference TOOL
    │     │     └─→ [preference_crud SKILL]
    │     │           └─→ [DataLoader] → preferences.json
    │     └─ Returns confirmation
    │
    ├→ [REPORTING AGENT]
    │     ├─ Calls generate_report TOOL
    │     │     └─→ [report_generation SKILL]
    │     │           └─→ [DataLoader] → all data files
    │     └─ Returns narrative report
    │
    └→ [TICKET AGENT]
          ├─ Calls get_ticket TOOL
          ├─ Calls validate_policy_compliance TOOL
          │     └─→ [policy_validation HOOK] → policies.json
          ├─ Calls resolve_ticket TOOL
          │     └─→ [ticket_resolution SKILL]
          ├─ Policy violation? → Escalate
          └─ Returns resolution or escalation notice

[HALLUCINATION DETECTION HOOK]
    ← Verifies agent response against actual data
    ← Prevents false claims ("balance is $X" if not actually $X)
    └─ Blocks response if mismatch found

[AUDIT TRAIL HOOK]
    ← Logs all operations (skill calls, errors, escalations)
    └─ Immutable record for compliance
```

### Trust Boundaries

**Boundary 1: User Input → Coordinator**
- Coordinator DOES NOT trust raw user input
- pre_request_validation hook checks: client ID exists, request format valid
- Result: Invalid requests rejected before agents run

**Boundary 2: Coordinator → Specialists**
- Coordinator confirms which agent should handle request
- Specialists receive pre-validated input
- Result: Specialists don't need defensive checks

**Boundary 3: Agents → Skills**
- Agents call tools; tools invoke skills
- Skills access DataLoader for deterministic reads
- Skills raise explicit ServiceError, never silent failures
- Result: No hallucinated data leaks

**Boundary 4: Skills → Data Layer**
- DataLoader enforces: no file I/O errors, no data mutations without validation
- All facts come from JSON (no generation/synthesis at skill level)
- Result: Data consistency guaranteed

**Boundary 5: Agent Response → Hallucination Hook**
- Before response returned to user: check claims against actual data
- Extract claims (balance: $X, status: active, etc.)
- Verify each claim against data files
- Result: False claims detected and blocked

## Error Handling & Policy Enforcement

### Error Categories (Explicit, Never Silent)

```python
ClientNotFoundError(client_id)           → "Client C001 not found"
InvalidTicketError(ticket_id, reason)    → "Ticket T123 invalid: missing issue"
PolicyViolationError(reason, policy)     → "Escalation required: high risk client"
PreferenceNotSetError(client_id, key)    → "Preference not set, using default"
HallucinationDetectedError(claim, fact)  → "Claim '$10K balance' but actual $12.5K"
EscalationRequiredError(reason)          → "Account suspended - escalation needed"
```

**Every error is explicit.** No `None` returns, no silent failures.

### Policy Validation Layers

```
Policy Layer 1: Client Eligibility
├─ Account suspended? → Escalate
├─ Risk score >= 80? → Escalate
└─ Eligible → Continue

Policy Layer 2: Action Compliance
├─ Action requires manager approval? → Escalate
├─ Amount > threshold? → Escalate
└─ Compliant → Continue

Policy Layer 3: Ticket Resolution
├─ Category requires approval? → Escalate
├─ Client is high-risk? → Escalate
└─ Auto-resolv → Continue
```

## Scalability & Extension Points

### Adding a New Agent

**File:** `src/agents/new_agent.py`

```python
class NewAgent(BaseAgent):
    def __init__(self):
        tools = get_new_agent_tools()  # Define in schemas.py
        super().__init__("new_agent", SYSTEM_PROMPT, tools)
        self.register_tool("tool_name", self._handle_tool)
    
    def _handle_tool(self, **kwargs):
        # Call corresponding skill
        return self.skill.do_something(kwargs)
```

**Steps:**
1. Create agent class (inherit from `BaseAgent`)
2. Define tools in `tools/schemas.py`
3. Add model tier to `model_registry.py`
4. Update coordinator routing logic
5. Create corresponding skill in `src/skills/`

### Adding a New Skill

**File:** `src/skills/new_skill.py`

```python
class NewSkill:
    def deterministic_operation(self, inputs):
        # Never hallucinate
        # Always retrieve data first
        # Raise ServiceError, never return None
        return result or handle_error()
```

**Steps:**
1. Implement deterministic operations
2. Use DataLoader for all fact access
3. Raise `ServiceError` subclasses
4. Register with agent via `register_tool()`

### Adding a New Hook

**File:** `src/hooks/new_hook.py`

```python
class NewHook:
    def enforce_rule(self, context):
        # Check condition
        # Log via AuditTrailHook
        # Raise error or return approval
        return validation_result
```

**Steps:**
1. Implement discrete validation/enforcement
2. Call from orchestrator at appropriate layer
3. Log violations via audit hook

## Design Quality Metrics

✓ **Separation of Concerns:** Agents ≠ Skills ≠ Hooks (independently testable)
✓ **No Hallucinations:** All claims verified against data
✓ **Explicit Errors:** Every error category named, handled
✓ **Auditability:** Every operation logged immutably
✓ **Cost Efficiency:** Model tiers matched to task complexity
✓ **Bounded Reasoning:** Each agent specializes, not generalist
✓ **Data Consistency:** Single source of truth (JSON files)
✓ **Policy Enforcement:** Layered checks, no escape clauses

## Deployment considerations

This architecture supports:
- **Replace JSON with Database:** DataLoader abstraction remains same
- **Add Authentication:** Pre-request hook enforces permissions
- **Add Rate Limiting:** Coordinator tracks per-client requests
- **Add Caching:** Skills can cache client profiles
- **Add Background Jobs:** Ticket resolution can run async
- **Add Webhooks:** Audit hooks can trigger external systems

All design decisions preserve these extensibility points.
