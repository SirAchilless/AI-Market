# NEXUS Terminal — Indian Equities Analysis Engine

NEXUS Terminal is a financial research web application and AI engine for Indian-listed equities (NSE). It strictly adheres to live tool grounding, verbatim citation tracking, deterministic rule engines, and SEBI compliance guidelines.

---

## 🌟 Core Architecture & Principles

1. **Zero Prior Knowledge:** The agent begins every session with zero assumptions or prior knowledge of the target stock. All data is fetched dynamically via live tools.
2. **Every Number is a Receipt:** Factual claims, numeric values, and dates end with an inline citation tag corresponding verbatim to the tool response envelope.
3. **Deterministic Verdicts:** Diagnostic red flags (`scan_red_flags`) and composite scoring (`compute_scorecard`) are executed by deterministic rule engines without LLM reclassification or softening.
4. **SEBI Compliance Enforced:** Server-side compliance filtering blocks advisory language (`buy`, `sell`, `recommend`, `target price`). All output carries a persistent non-advisory research disclaimer.

---

## 🛠️ Integrated Tool Suite

| Tool | Citation Tag | Description |
| :--- | :--- | :--- |
| **Market Data** | `[get_price_history]` | OHLCV, 50/200 DMAs, ATH/ATL, price percentiles, and NSE vs Yahoo conflict detection (>1.5% divergence). |
| **Fundamentals** | `[get_fundamentals]` | P/E, P/B, ROE, ROCE, D/E, EPS, Sales/PAT 3-Year CAGRs, OCF/PAT ratio. |
| **Shareholding** | `[get_shareholding]` | Promoter, FII, DII, Public %, Promoter pledge %, and QoQ deltas. |
| **Peer Resolver** | `[resolve_peers]` | Resolves industry peers and market cap tier index. |
| **Sector News** | `[get_sector_news]` | Tavily-sourced sector news articles and snippets. |
| **Red Flags Engine** | `[scan_red_flags]` | Diagnostic checks returning `PASS`, `WARN`, `FAIL`, `NA`, or `CONFLICT`. |
| **Scorecard Engine** | `[compute_scorecard]` | Deterministic 0.0 – 10.0 sub-scores and overall scorecard number. |

---

## 🚀 Quick Start & Usage

### 1. Installation
Clone the repository and install dependencies:
```bash
git clone https://github.com/SirAchilless/AI-Market.git
cd AI-Market
export PYTHONPATH=src
```

### 2. Run Command Line Interface (CLI)
Analyze any NSE stock symbol (e.g., `RELIANCE`, `TCS`, `INFY`):
```bash
python3 -m nexus_terminal.cli RELIANCE
```

### 3. Launch Web Terminal Interface
Start the dark-mode terminal web server:
```bash
python3 -m nexus_terminal.web.app
```
Open `http://localhost:8080` in your web browser.

---

## 🧪 Running Unit & Integration Tests

Execute the comprehensive test suite verifying adapters, sequence enforcement, citation validation, compliance filters, and red-flag engines:
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p "test_*.py"
```

---

## 📄 System Specification Documentation

All architectural and product specification documents are saved in `docs/`:
- [`docs/architecture.md`](docs/architecture.md): System Overview, Service Mesh, Tool Router, Citation Validator.
- [`docs/design.md`](docs/design.md): Terminal UI Specifications, Visual Tokens, Badges, Audit Drawer.
- [`docs/memory.md`](docs/memory.md): Session Ephemerality, Audit Store Partitioning.
- [`docs/phases.md`](docs/phases.md): Delivery Roadmap (Phases 0 through 7).
- [`docs/requirements.md`](docs/requirements.md): Functional (FR-1 to FR-18) & Non-Functional Requirements.
- [`docs/rules.md`](docs/rules.md): System Prompt, Tool Sequence Rules, Handling Conflicts/Gaps.

---

*Disclaimer: NEXUS Terminal is an automated equity research platform. All output represents research data and does not constitute investment advice.*
