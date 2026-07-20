# NEXUS Terminal — Requirements

## 1. Product Summary
NEXUS Terminal is a web application that lets users research Indian-listed equities through an AI analysis agent. The agent has **no prior knowledge** of any company — every fact in its output must come from a live tool call made during that session. The product is explicitly **research output, not investment advice** (SEBI-sensitive).

## 2. Users
- Retail investors doing pre-purchase or pre-sale diligence
- Analysts wanting a fast, citation-backed first pass on a stock
- Internal compliance/QA reviewers auditing agent output

## 3. Functional Requirements

### 3.1 Stock Lookup & Session
- FR-1: User can search/select an NSE-listed symbol.
- FR-2: Each analysis run is a fresh session — no memory of prior sessions or other stocks is injected into the agent's context.
- FR-3: User can ask follow-up questions within the same session; agent may re-call tools as needed.

### 3.2 Agent Tool Layer
- FR-4: System exposes exactly these callable tools to the agent, each with a fixed schema and citation tag:
  - `get_price_history` — OHLCV, DMAs, ATH/ATL, percentile gauges
  - `get_fundamentals` — P/E, P/B, ROE, ROCE, D/E, EPS, margins, CAGRs, OCF/PAT
  - `get_shareholding` — promoter/FII/DII/public %, pledge %, QoQ deltas
  - `resolve_peers` — peer symbol list by industry/market cap
  - `get_sector_news` — Tavily-sourced sector news (title, URL, snippet, date)
  - `scan_red_flags` — deterministic PASS/WARN/FAIL/NA diagnostics
  - `compute_scorecard` — deterministic 0–10 sub-scores and final score
- FR-5: System enforces call order: `get_price_history`, `get_fundamentals`, `get_shareholding`, `resolve_peers` must all be called before any analytical text is generated. `scan_red_flags` and `compute_scorecard` must be called last.
- FR-6: `scan_red_flags` and `compute_scorecard` verdicts are terminal — the UI and agent must not display a softened, reclassified, or overridden version.

### 3.3 Output Rendering
- FR-7: Output is grouped into fixed sections: Valuation, Growth, Financial Health, Momentum, Red Flags, Sector Context.
- FR-8: Every bullet renders with exactly one factual claim, ≤2 sentences, and a visible citation tag (or combination of tags) linking to the tool response that produced it.
- FR-9: Numbers displayed must match tool output verbatim — no client-side rounding, interpolation, or "approx" language.
- FR-10: Missing data renders as "data unavailable [tool_name]", never blank or zero.
- FR-11: `NA` red-flag results render as "not available" — visually distinct from PASS, and never counted as a pass in any aggregate.
- FR-12: Price conflicts (Yahoo vs NSE divergence >1.5%) render both values side-by-side with a conflict indicator — no silent pick or averaging.
- FR-13: Final scorecard number renders verbatim with no additional agent-generated verdict layered on top.

### 3.4 Compliance
- FR-14: A server-side output filter blocks/flags any response containing "recommend," "buy," "sell," "target price," or configured synonyms before it reaches the user.
- FR-15: Every session output carries a persistent disclaimer that this is research output, not investment advice.
- FR-16: Full tool-call transcript for a session is retained for audit (see `memory.md`) independent of any user-facing chat history.

### 3.5 Peer & Sector Context
- FR-17: Peer comparisons must cite both `resolve_peers` and whichever metric tool supplied the compared figure.
- FR-18: If `get_sector_news` returns nothing relevant, the Sector Context section states unavailability rather than being filled from general knowledge or omitted.

## 4. Non-Functional Requirements
- NFR-1: **Accuracy over fluency** — any conflict between agent phrasing and tool-verbatim data is a bug, not a style choice.
- NFR-2: **Auditability** — every rendered claim must be traceable to a specific tool call/response in logs.
- NFR-3: **Latency** — full first-pass analysis (7 tool calls + generation) target < 15s p95.
- NFR-4: **Availability** — graceful degradation per-tool (a failed tool reports failure in its section, doesn't blank the whole page).
- NFR-5: **Security** — market-data API keys server-side only; agent has no trade-execution capability, ever.
- NFR-6: **Data freshness** — price/shareholding data timestamped and displayed; stale data (>1 trading day for price) flagged in UI.
- NFR-7: **Regulatory** — no feature may produce prescriptive investment language (SEBI research-analyst regulations).

## 5. Out of Scope (v1)
- Brokerage / order execution / watchlists tied to trading
- Portfolio tracking or P&L
- Cross-session "the agent remembers you" personalization
- Non-Indian-listed equities
- Any recommendation, rating, or target-price feature
