# NEXUS Terminal — Architecture

## 1. System Overview

```
┌─────────────┐     ┌──────────────────┐     ┌───────────────────────┐
│   Browser    │◄───►│  API Gateway /    │◄───►│  Orchestrator Service  │
│  (Terminal   │     │  Auth / Rate      │     │  (Agent Loop Manager)  │
│   UI, React) │     │  Limiter          │     │                        │
└─────────────┘     └──────────────────┘     └──────────┬────────────┘
                                                           │
                                             ┌─────────────┴─────────────┐
                                             │      Claude (Anthropic API) │
                                             │   with tool-use enabled     │
                                             └─────────────┬─────────────┘
                                                           │ tool_use / tool_result
                                             ┌─────────────┴─────────────┐
                                             │        Tool Router          │
                                             │  (enforces call sequence,   │
                                             │   citation schema, verdict  │
                                             │   immutability)              │
                                             └───┬──────┬──────┬──────┬────┘
                    ┌────────────────────────────┘      │      │      └───────────────┐
                    ▼                                    ▼      ▼                      ▼
          ┌──────────────────┐              ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐
          │ Market Data       │              │ Fundamentals │ │ Shareholding │ │ Sector News       │
          │ Adapter           │              │ Adapter      │ │ Adapter      │ │ Adapter (Tavily)  │
          │ (NSE + Yahoo,     │              │ (filings /   │ │ (BSE/NSE     │ │                   │
          │  conflict check)  │              │  ratios DB)  │ │  disclosures)│ │                   │
          └──────────────────┘              └──────────────┘ └──────────────┘ └──────────────────┘
                    ▲
                    │
          ┌──────────────────┐              ┌────────────────────┐
          │ Peer Resolver     │              │ Rule Engines         │
          │ (industry/mcap    │              │ - Red Flag Scanner   │
          │  index)           │              │ - Scorecard Calculator│
          └──────────────────┘              └────────────────────┘
```

## 2. Components

### 2.1 Frontend (Browser)
- Terminal-style single-page app (see `design.md`).
- Renders chat stream, per-section panels (Valuation, Growth, Financial Health, Momentum, Red Flags, Sector Context), and a persistent scorecard/red-flag summary strip.
- Renders citation tags as inline chips; clicking a chip opens the raw tool response used for that claim (from the audit trail, not re-fetched).
- Never calls tools or the LLM directly — all requests go through the API Gateway.

### 2.2 API Gateway
- AuthN/session issuance, per-user rate limiting, request validation.
- Strips/rejects any client-supplied "prior knowledge" payload — session always starts clean per FR-2.

### 2.3 Orchestrator Service (Agent Loop Manager)
- Owns the system prompt (see `rules.md`) and the Claude tool-use conversation loop.
- Responsible for **enforcing tool call order** independent of what the model chooses to do first:
  - Blocks generation of analytical text until `get_price_history`, `get_fundamentals`, `get_shareholding`, `resolve_peers` have all returned.
  - Blocks `scan_red_flags` / `compute_scorecard` from being called before the above four.
  - Once `scan_red_flags` / `compute_scorecard` return, locks their verdicts as immutable — the orchestrator diff-checks the model's final text against verdict strings and rejects/regenerates if the model softened, reclassified, or contradicted a verdict.
- Runs the **citation validator** (see 2.5) on every model output before it's streamed to the client.
- Runs the **compliance filter** (SEBI forbidden-terms list) on every model output before it's streamed to the client.

### 2.4 Tool Router
- Single point through which the model's `tool_use` blocks are dispatched to backend adapters.
- Normalizes every adapter response into a common envelope: `{ tool, timestamp, status: PASS|WARN|FAIL|NA|CONFLICT, data, source }`.
- Logs every request/response pair to the audit store (see `memory.md`) keyed by session ID, independent of what the model chooses to cite.

### 2.5 Citation Validator
- Parses the model's draft output for citation tags.
- Cross-checks every numeric/date/factual token against the raw tool responses logged for that session.
- Rejects output containing:
  - A number not present verbatim in any logged tool response.
  - A claim with zero citation tags.
  - A claim citing a tool that wasn't actually called in this session.
- On rejection, sends the draft back to the orchestrator with a structured error for regeneration (not silently auto-corrected, to avoid masking model drift).

### 2.6 Data Adapters
- **Market Data Adapter**: fetches OHLCV/DMA/ATH-ATL from NSE and Yahoo in parallel; if divergence > 1.5%, returns `status: CONFLICT` with both values rather than resolving them.
- **Fundamentals Adapter**: ratios/CAGR/margins from filings-derived database.
- **Shareholding Adapter**: promoter/FII/DII/public/pledge % and QoQ deltas from exchange disclosures.
- **Peer Resolver**: industry + market-cap bucket lookup, returns peer symbol list only (no analysis).
- **Sector News Adapter**: wraps Tavily search, returns title/URL/snippet/date; returns empty array (not a fabricated summary) when nothing relevant is found.
- **Red Flag Rule Engine**: deterministic, versioned rule set producing PASS/WARN/FAIL/NA per check — no LLM involvement in verdict generation.
- **Scorecard Rule Engine**: deterministic weighted scoring from adapter outputs — no LLM involvement in score generation.

## 3. Data Flow (Happy Path)
1. User selects symbol → Orchestrator opens new session, sends system prompt + user turn to Claude.
2. Claude issues `tool_use` for the four required data tools (order may vary; orchestrator gates final generation until all four are back).
3. Tool Router dispatches to adapters, logs raw responses, returns normalized `tool_result` blocks to Claude.
4. Claude issues `scan_red_flags`, then `compute_scorecard`.
5. Claude drafts grouped bullet output.
6. Citation Validator + Compliance Filter run; on pass, stream to client; on fail, regenerate (max N retries, then degrade to "data unavailable" for the offending bullet).
7. Frontend renders sectioned panels + scorecard strip; audit record persisted.

## 4. Deployment
- Containerized services (Gateway, Orchestrator, Tool Router, each Adapter) behind an internal service mesh; only the Gateway is internet-facing.
- Read-only market-data credentials; no write/execution credentials exist in this system at all.
- Horizontal scaling on Orchestrator and Adapters independently; rule engines are stateless and cheap to scale.
- Structured logging (session ID, tool call, latency, verdict) shipped to a central log store for compliance audit (see `memory.md`).

## 5. Failure Modes
| Failure | Behavior |
|---|---|
| One adapter times out/errors | That section renders "data unavailable [tool_name]"; other sections proceed normally |
| Price source conflict >1.5% | Render both values + conflict badge; never averaged or silently chosen |
| Model tries to skip required tool calls | Orchestrator blocks generation, force-injects missing tool call |
| Model output contains forbidden compliance term | Blocked pre-render, regenerated |
| Model contradicts a red-flag/scorecard verdict | Blocked pre-render, regenerated with verdict re-injected verbatim |
| `scan_red_flags` returns NA | Rendered as "not available," excluded from any pass/fail tally |
