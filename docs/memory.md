# NEXUS Terminal — Memory & Session Model

## 1. Core Principle
NEXUS Terminal deliberately has **no cross-session memory of stock knowledge**. This is a product requirement, not a limitation to be worked around: it's what guarantees every claim in the output is traceable to a tool call made in the current session, rather than to stale or hallucinated recollection from a prior run.

There are two entirely separate kinds of "memory" in this system, and they must never be conflated:
1. **Agent context** — what the model can see and reason over. Ephemeral, session-scoped, zero prior knowledge.
2. **Audit log** — what the system retains for compliance/debugging. Persistent, but never fed back into the agent's context as "knowledge."

## 2. Agent Context (Ephemeral, Session-Scoped)

### 2.1 What's in it
- The system prompt (`rules.md`).
- The current session's tool calls and their raw results.
- The current session's user turns and the agent's prior turns *within this session only*.

### 2.2 What's explicitly excluded
- Any summary, embedding, or "learned fact" about a company carried over from a previous session — even the same user analyzing the same stock yesterday starts from zero today.
- Any general training-data knowledge about the specific company, its management, or recent controversies. The agent may have such knowledge latently, but the product rules (`rules.md` §1) forbid using it — enforcement is via the system prompt plus spot-audit review, since this specific constraint can't be mechanically validated the way citation-checking can.
- Cross-user aggregation — one user's session never informs another user's session output.

### 2.3 Lifecycle
- Created on symbol selection (FR-2).
- Lives for the duration of the chat session (follow-ups accumulate within it).
- Discarded (not archived into agent-usable memory) when the session ends. Nothing from it is summarized into any persistent "profile" of the stock or the user for agent-context purposes.

## 3. Audit Log (Persistent, Never Re-Injected as Knowledge)

### 3.1 Purpose
- Regulatory defensibility: reconstruct exactly what data supported exactly what claim, for any historical session.
- Debugging: diagnose citation-validator rejections, adapter failures, conflict occurrences.
- Quality monitoring: track red-flag/scorecard verdict distributions, forbidden-term filter hit rates, discrepancy reports (per `phases.md` Phase 6).

### 3.2 What's logged, per session
- Session ID, symbol, timestamp, user ID (for support/audit, not personalization).
- Every tool call: tool name, request params, raw response, status (`PASS/WARN/FAIL/NA/CONFLICT`), latency.
- Every model draft output and the citation-validator/compliance-filter verdict on it (pass, or rejection reason + retry count).
- Final rendered output shown to the user.

### 3.3 Hard boundary
- The audit log is queryable by humans (compliance, support, debugging tooling) and by evaluation/monitoring jobs.
- It is **never** queried by the live agent mid-session and fed back in as context. If a future feature wants "show me how this stock's scorecard changed over time," that is an explicit, user-visible, separately-labeled historical comparison feature reading directly from the audit log's deterministic rule-engine outputs — not the LLM being given memory of its own past commentary.

## 4. Why This Split Matters
- If agent context and audit log were merged, a bug or drift in one session's output could silently seed the next session's "knowledge," compounding hallucination risk over time — the opposite of the citation-discipline goal in `rules.md`.
- Keeping the audit log LLM-inaccessible at runtime also keeps the compliance story simple: any regulator question ("why did the agent say X on date Y") is answered from a deterministic log lookup, not from asking the model to explain itself after the fact.

## 5. Data Retention
- Audit logs: retained per regulatory requirement for research-analyst-style output (confirm exact retention period with compliance/legal before launch — not fixed here to avoid stating an unverified regulatory figure).
- Session agent context: not retained beyond the live session's operational needs (e.g., short operational TTL for support debugging of in-flight errors), and in no case reused as model input for a different session.

## 6. Explicit Non-Goals
- No user "memory" feature (e.g., "remember I prefer conservative reads") in v1 — would risk biasing supposedly-neutral tool-grounded output.
- No stock "memory" feature (e.g., agent recalling last week's analysis of the same stock without re-calling tools) in v1 — every session re-derives from fresh tool calls, even if the answer ends up identical to yesterday's.
