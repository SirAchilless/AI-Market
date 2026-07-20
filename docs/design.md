# NEXUS Terminal — Design

## 1. Design Principles
- **Terminal, not chatbot.** The product should feel like a professional data terminal (Bloomberg/NSE-terminal register) that happens to have a conversational layer, not a chat app that happens to show some numbers.
- **Every number is a receipt.** Citations are not footnotes — they are first-class, always-visible UI elements. A number without a visible citation chip should look visually "broken" to the user.
- **Verdicts are loud, prose is quiet.** Deterministic outputs (red flags, scorecard) get fixed visual treatment that the LLM's prose cannot override or restyle.
- **Absence is informative.** "Data unavailable," "NA," and "CONFLICT" are distinct, deliberately visible states — never blank space, never silently omitted.

## 2. Visual Language
- **Theme**: dark background (near-black, e.g. `#0B0E11`), monospace/tabular numeric font (e.g. IBM Plex Mono / JetBrains Mono) for all figures; a clean sans (e.g. Inter) for prose bullets.
- **Color coding** (status badges, consistent everywhere):
  - PASS — green (`#3FB950`)
  - WARN — amber (`#D29922`)
  - FAIL — red (`#F85149`)
  - NA — neutral gray (`#6E7681`), never green or red
  - CONFLICT — violet/purple (`#A371F7`), visually distinct from WARN so it's never mistaken for a soft warning
- **Citation chips**: small, pill-shaped, monospace, low-contrast until hovered/clicked (e.g. `[get_fundamentals]` rendered as a muted tag inline with the claim it supports). Clicking opens a side drawer with the raw tool response and timestamp from the audit log.

## 3. Layout

### 3.1 Header / Symbol Bar
- Symbol, exchange, last price + timestamp, DMA badges — all sourced from `get_price_history`, each with its citation chip.
- Persistent disclaimer strip: "Research output, not investment advice" — always visible, never dismissible.

### 3.2 Scorecard / Red Flag Strip (always visible, sticky)
- Left: final `compute_scorecard` number, rendered large, verbatim, with a small "as computed by scorecard engine" label — no agent-authored adjective attached to it.
- Right: row of red-flag badges (one per check from `scan_red_flags`), colored per §2. Hovering a badge shows the specific check name and status.

### 3.3 Sectioned Analysis Panel
- Six fixed sections in fixed order: **Valuation → Growth → Financial Health → Momentum → Red Flags → Sector Context.**
- Each section is a card containing bullets; each bullet is one line/claim + inline citation chip(s).
- "Data unavailable [tool_name]" bullets render in the same card, in muted italic, so the gap is visible in-place rather than the section just being shorter.
- Red Flags section mirrors the sticky strip's badges but with the full explanatory bullet per check, including NA checks explicitly labeled "not available."
- Sector Context section, when `get_sector_news` returns nothing, shows a single muted bullet: "Sector context unavailable [get_sector_news]" rather than an empty card.

### 3.4 Peer Comparison
- Small table pinned near Valuation/Growth, sourced from `resolve_peers` + whichever metric tool: symbol, key metric, delta vs. subject stock. Each row/column header carries its citation chip.

### 3.5 Conflict Display
- When `get_price_history` returns `CONFLICT`, the header price field splits into two labeled sub-values ("NSE: ₹X" / "Yahoo: ₹Y") with the violet conflict badge — never a single averaged/blended number.

### 3.6 Chat / Follow-up Input
- Sits below the panels, styled as a terminal prompt (`>` prefix), not a rounded chat bubble UI — reinforces "tool," not "assistant chit-chat."
- Follow-up responses render using the same bullet + citation format, appended to the relevant section or as a new inline card — never as free-flowing unstructured chat prose.

## 4. Interaction Rules
- No number anywhere in the UI is clickable/editable — this is read-only research output, reinforcing no-execution capability.
- Citation chip click never re-runs a live fetch; it opens the exact logged response from that session (auditability, not re-querying).
- Any attempt by a user to elicit advisory language ("just tell me buy/sell") surfaces a small inline system note ("NEXUS Terminal provides research output, not recommendations") rather than a hard block screen — keeps the experience calm, not punitive.

## 5. Accessibility
- Status colors always paired with text labels (PASS/WARN/FAIL/NA/CONFLICT), not color alone, for colorblind users.
- Monospace figures maintain consistent column alignment in tables for scanability.
- Citation chips and badges have accessible hover/focus states and are keyboard-navigable.

## 6. Empty/Loading States
- While tools are in flight, each section shows a skeleton state labeled with the tool it's waiting on (e.g. "Fetching fundamentals…") — never a generic spinner, so the user always knows what's pending and in what order (reinforcing the enforced tool sequence from `architecture.md`).
