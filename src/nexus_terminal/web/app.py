"""
NEXUS Terminal Web Interface - Renders interactive dark-mode terminal UI.
"""

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from ..agent.agent import NexusAnalysisAgent

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NEXUS Terminal — Equity Analysis</title>
    <style>
        :root {
            --bg-color: #0B0E11;
            --card-bg: #161B22;
            --border-color: #30363D;
            --text-main: #E6EDE3;
            --text-muted: #8B949E;
            --accent-color: #58A6FF;
            --pass-color: #3FB950;
            --warn-color: #D29922;
            --fail-color: #F85149;
            --na-color: #6E7681;
            --conflict-color: #A371F7;
            --font-mono: "JetBrains Mono", "IBM Plex Mono", "Courier New", monospace;
            --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            background-color: var(--bg-color);
            color: var(--text-main);
            font-family: var(--font-sans);
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            max-width: 1200px;
            margin: 0 auto;
        }

        header {
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .symbol-title {
            font-size: 1.5rem;
            font-weight: 700;
            color: #FFF;
        }

        .disclaimer-banner {
            background: #1C2128;
            border-left: 4px solid var(--accent-color);
            padding: 10px 14px;
            font-size: 0.85rem;
            color: var(--text-muted);
            border-radius: 4px;
        }

        .sticky-summary-strip {
            position: sticky;
            top: 10px;
            z-index: 100;
            background: rgba(22, 27, 34, 0.95);
            backdrop-filter: blur(8px);
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 14px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .score-box {
            display: flex;
            align-items: baseline;
            gap: 8px;
        }

        .score-num {
            font-family: var(--font-mono);
            font-size: 2.2rem;
            font-weight: bold;
            color: var(--pass-color);
        }

        .badges-row {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }

        .badge {
            font-family: var(--font-mono);
            font-size: 0.75rem;
            padding: 4px 10px;
            border-radius: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }

        .badge-PASS { background: rgba(63, 185, 80, 0.2); color: var(--pass-color); border: 1px solid var(--pass-color); }
        .badge-WARN { background: rgba(210, 153, 34, 0.2); color: var(--warn-color); border: 1px solid var(--warn-color); }
        .badge-FAIL { background: rgba(248, 81, 73, 0.2); color: var(--fail-color); border: 1px solid var(--fail-color); }
        .badge-NA { background: rgba(110, 118, 129, 0.2); color: var(--na-color); border: 1px solid var(--na-color); }
        .badge-CONFLICT { background: rgba(163, 113, 247, 0.2); color: var(--conflict-color); border: 1px solid var(--conflict-color); }

        .panels-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
            gap: 16px;
        }

        .panel-card {
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 16px;
        }

        .panel-card h3 {
            font-size: 1rem;
            color: var(--accent-color);
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 8px;
            margin-bottom: 12px;
        }

        ul.bullet-list {
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        ul.bullet-list li {
            font-size: 0.9rem;
            line-height: 1.4;
        }

        .citation-chip {
            font-family: var(--font-mono);
            font-size: 0.75rem;
            background: #21262D;
            color: var(--accent-color);
            border: 1px solid #30363D;
            padding: 2px 6px;
            border-radius: 4px;
            cursor: pointer;
            margin-left: 6px;
            display: inline-block;
        }

        .citation-chip:hover {
            background: #30363D;
            color: #FFF;
        }

        .terminal-input-bar {
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 12px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .prompt-symbol {
            font-family: var(--font-mono);
            color: var(--pass-color);
            font-weight: bold;
        }

        .terminal-input {
            background: transparent;
            border: none;
            outline: none;
            color: var(--text-main);
            font-family: var(--font-mono);
            font-size: 1rem;
            width: 100%;
        }

        .run-btn {
            background: var(--accent-color);
            color: #000;
            font-weight: 600;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
        }

        /* Side Drawer for Audit Log */
        #audit-drawer {
            position: fixed;
            right: -400px;
            top: 0;
            width: 380px;
            height: 100%;
            background: #161B22;
            border-left: 1px solid var(--border-color);
            padding: 20px;
            box-shadow: -4px 0 20px rgba(0,0,0,0.5);
            transition: right 0.3s ease;
            z-index: 1000;
            overflow-y: auto;
        }

        #audit-drawer.open { right: 0; }
        .drawer-close {
            float: right;
            cursor: pointer;
            color: var(--text-muted);
            font-size: 1.2rem;
        }
        pre.json-view {
            font-family: var(--font-mono);
            font-size: 0.78rem;
            background: #0D1117;
            padding: 10px;
            border-radius: 4px;
            color: #7EE787;
            white-space: pre-wrap;
            margin-top: 10px;
        }
    </style>
</head>
<body>

    <header>
        <div>
            <div class="symbol-title" id="symbol-title">NEXUS TERMINAL — RELIANCE.NS</div>
            <div style="font-size:0.8rem; color: var(--text-muted);">Exchange: NSE | Verified Live Tool Pipeline</div>
        </div>
        <div class="disclaimer-banner">
            ⚠️ Research output, not investment advice (SEBI Compliance Enforced)
        </div>
    </header>

    <div class="sticky-summary-strip">
        <div class="score-box">
            <span style="font-size:0.85rem; color: var(--text-muted);">Scorecard Verdict:</span>
            <span class="score-num" id="verdict-num">7.8</span>
            <span style="font-size:0.85rem; color: var(--text-muted);">/ 10</span>
        </div>
        <div class="badges-row" id="red-flag-badges">
            <span class="badge badge-PASS">Pledge: PASS</span>
            <span class="badge badge-PASS">D/E: PASS</span>
            <span class="badge badge-PASS">OCF/PAT: PASS</span>
            <span class="badge badge-PASS">Promoter QoQ: PASS</span>
        </div>
    </div>

    <div class="terminal-input-bar">
        <span class="prompt-symbol">NEXUS&gt;</span>
        <input type="text" id="symbol-input" class="terminal-input" placeholder="Enter NSE stock symbol (e.g. TCS, INFY, RELIANCE)..." value="RELIANCE">
        <button class="run-btn" onclick="runAnalysis()">Analyze Stock</button>
    </div>

    <div class="panels-grid" id="panels-container">
        <!-- Rendered dynamically -->
    </div>

    <div id="audit-drawer">
        <span class="drawer-close" onclick="closeDrawer()">✕</span>
        <h3 style="color:var(--accent-color); margin-bottom: 10px;">Raw Tool Receipt</h3>
        <p style="font-size:0.8rem; color:var(--text-muted);">Verbatim Tool Audit Log Response</p>
        <pre class="json-view" id="json-receipt">Select a citation chip to view receipt...</pre>
    </div>

    <script>
        let currentAuditLog = [];

        async function runAnalysis() {
            const sym = document.getElementById('symbol-input').value.trim() || 'RELIANCE';
            const resp = await fetch(`/api/analyze?symbol=${encodeURIComponent(sym)}`);
            const data = await resp.json();

            document.getElementById('symbol-title').innerText = `NEXUS TERMINAL — ${data.symbol}.NS`;
            document.getElementById('verdict-num').innerText = data.scorecard_verdict;
            currentAuditLog = data.audit_log;

            // Render Red Flag Badges
            const rfTool = data.audit_log.find(t => t.tool === '[scan_red_flags]');
            if (rfTool) {
                const badgesHtml = rfTool.data.checks.map(c => `
                    <span class="badge badge-${c.status}">${c.check}: ${c.status}</span>
                `).join('');
                document.getElementById('red-flag-badges').innerHTML = badgesHtml;
            }

            // Render Panels
            renderMarkdownPanels(data.report_markdown);
        }

        function renderMarkdownPanels(mdText) {
            const container = document.getElementById('panels-container');
            container.innerHTML = '';

            const sections = mdText.split('#### ').slice(1);
            sections.forEach(sec => {
                const lines = sec.trim().split('\n');
                const title = lines[0].split('\n')[0];
                const bullets = lines.slice(1).filter(l => l.trim().startswith('- '));

                let cardHtml = `<div class="panel-card"><h3>${title}</h3><ul class="bullet-list">`;
                lines.slice(1).forEach(l => {
                    if (l.trim().startsWith('- ')) {
                        let text = l.trim().substring(2);
                        // Convert tags to chips
                        text = text.replace(/\\[(get_[a_z_]+|scan_[a_z_]+|compute_[a_z_]+)(?:,[^\\]]+)?\\]/g, function(match) {
                            return `<span class="citation-chip" onclick="showReceipt('${match}')">${match}</span>`;
                        });
                        cardHtml += `<li>${text}</li>`;
                    }
                });
                cardHtml += `</ul></div>`;
                container.innerHTML += cardHtml;
            });
        }

        function showReceipt(tag) {
            const match = currentAuditLog.find(item => item.tool === tag);
            if (match) {
                document.getElementById('json-receipt').innerText = JSON.stringify(match, null, 2);
            } else {
                document.getElementById('json-receipt').innerText = "No receipt logged for " + tag;
            }
            document.getElementById('audit-drawer').classList.add('open');
        }

        function closeDrawer() {
            document.getElementById('audit-drawer').classList.remove('open');
        }

        // Initial run
        runAnalysis();
    </script>
</body>
</html>
"""

class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
        elif self.path.startswith("/api/analyze"):
            from urllib.parse import parse_qs, urlparse
            query = parse_qs(urlparse(self.path).query)
            sym = query.get("symbol", ["RELIANCE"])[0]

            agent = NexusAnalysisAgent()
            res = agent.analyze_symbol(sym)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(res).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

def run_server(port: int = 8080):
    server = HTTPServer(("0.0.0.0", port), RequestHandler)
    print(f"NEXUS Terminal UI Server running at http://localhost:{port}")
    server.serve_forever()

if __name__ == "__main__":
    run_server()
