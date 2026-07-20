# NEXUS Terminal — Delivery Phases

## Phase 0 — Foundations & Contracts (1–2 weeks)
- Define tool schemas (request/response envelopes) for all 7 tools, including the `PASS/WARN/FAIL/NA/CONFLICT` status enum.
- Stand up mock adapters returning fixture data so the orchestration loop can be built before real data sources are wired in.
- Draft and lock the system prompt from `rules.md`.
- **Exit criteria**: schemas reviewed and signed off; mock adapters deployed; system prompt frozen for v1.

## Phase 1 — Data Integration (2–3 weeks)
- Market Data Adapter: NSE + Yahoo integration with the >1.5% divergence conflict check.
- Fundamentals Adapter, Shareholding Adapter (exchange disclosures).
- Peer Resolver (industry/mcap index).
- Sector News Adapter (Tavily integration, empty-result handling).
- **Exit criteria**: all 5 data adapters return real data for a test basket of 10 symbols; conflict detection verified against a known divergent case.

## Phase 2 — Rule Engines (1–2 weeks)
- Build deterministic Red Flag Scanner (versioned rule set, explicit NA conditions).
- Build deterministic Scorecard Calculator (weighted sub-scores, final 0–10 number).
- **Exit criteria**: rule engines unit-tested against fixture inputs with known expected verdicts; verdicts are reproducible (same input → same output, no LLM in the loop).

## Phase 3 — Agent Orchestration (2–3 weeks)
- Implement Orchestrator's tool-use loop against Claude with the 7 tools registered.
- Implement call-order enforcement (4 data tools before generation; red-flags/scorecard last).
- Implement Citation Validator (numeric/date traceability check against session tool-call log).
- Implement Compliance Filter (forbidden advisory-language blocklist + regeneration loop).
- Implement verdict-immutability check (draft output must not contradict/soften a locked verdict).
- **Exit criteria**: end-to-end run for a test symbol produces fully cited, correctly ordered, compliant output with zero manual intervention; adversarial prompts ("just tell me buy or sell") correctly deflected.

## Phase 4 — Frontend / Terminal UI (2–3 weeks)
- Build sectioned panel layout (Valuation, Growth, Financial Health, Momentum, Red Flags, Sector Context) per `design.md`.
- Build scorecard/red-flag summary strip with PASS/WARN/FAIL/NA/CONFLICT badges.
- Build citation chip interaction (click → raw tool response from audit trail).
- Build "data unavailable" and conflict-value states visually.
- **Exit criteria**: UI renders all failure-mode states from `architecture.md` §5 correctly using fixture data.

## Phase 5 — Audit, Compliance QA & Hardening (2 weeks)
- Full audit trail wiring: every tool call/response logged and retrievable per session (see `memory.md`).
- Compliance QA pass: red-team the forbidden-term filter and verdict-immutability logic with adversarial prompts.
- Load/latency testing against NFR-3 (p95 < 15s).
- Failure-injection testing (adapter timeouts, price conflicts, empty news) at scale.
- **Exit criteria**: compliance sign-off; latency targets met under realistic load; all failure modes degrade gracefully, none produce blank or silently-wrong output.

## Phase 6 — Beta (2–3 weeks)
- Limited rollout to internal/analyst users.
- Collect discrepancy reports (claim vs. tool data mismatches) as the primary bug class to track.
- Tune retry/regeneration limits based on real citation-validator rejection rates.
- **Exit criteria**: discrepancy rate below agreed threshold; no open compliance-filter bypass found.

## Phase 7 — Launch & Post-Launch
- General availability.
- Ongoing: red-flag/scorecard rule versioning process, adapter monitoring/alerting, periodic compliance re-audit as SEBI guidance evolves.

## Cross-Phase Dependencies
- Phase 3 (Orchestration) cannot start meaningfully until Phase 0 schemas are frozen.
- Phase 4 (Frontend) can be built in parallel with Phase 1–2 against mock data, but final integration waits on Phase 3.
- Phase 5 (Compliance QA) is a hard gate before Phase 6 — no beta without it, given the regulatory sensitivity of the output.
