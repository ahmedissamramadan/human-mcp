#!/usr/bin/env python3
"""
Render Human MCP v1.0.1 English Media Kit in Artelligence Unified Design System v3.0:
  - Midnight Violet Obsidian (#0A0612, #7C3AED, #A78BFA, #C4B5FD, #E0A96D, #F6F3FC, #A59DB8)
  - True Liquid Glass panels (28-30px radius, 4-sided optical rims, violet+amber ambient orbs)
  - Signature 56.9deg optical beam & 48px violet grid
  - Exact geometric A logo mark + ARTELLIGENCE uppercase wordmark
Outputs:
  - 8x 1080x1350 PNG slides + compiled Human_MCP_Carousel_EN_v3_1080x1350.pdf
  - 1x 1200x675 PNG Hero Banner (EN) for README / X / LinkedIn
  - 1x 1080x1920 PNG Vertical Story Card (EN)
  - 1x 1080x1920 MP4 Launch Reel (EN) via ffmpeg
"""

import subprocess
from pathlib import Path
from PIL import Image

OUT_DIR = Path(__file__).resolve().parent
HTML_DIR = OUT_DIR / "_html_v3"
SLIDES_DIR = OUT_DIR / "carousel_en_v3_1080x1350"
HTML_DIR.mkdir(parents=True, exist_ok=True)
SLIDES_DIR.mkdir(parents=True, exist_ok=True)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

LOGO_SVG = """<svg class="brand-svg" viewBox="0 0 1076 1000" aria-hidden="true" fill="currentColor"><circle cx="124.80" cy="793.85" r="124.80"/><path d="M 404.16,11.80 C 413.44,-4.40 436.91,-4.09 445.76,12.34 L 888.70,834.83 C 921.86,896.41 968.00,987.50 1073.25,992.50 C 1076.00,994.00 1075.00,1000.00 1069.50,1000.00 L 788.45,1000.00 C 711.66,1000.00 641.07,957.84 604.66,890.23 L 279.88,287.14 C 269.83,268.48 270.12,245.95 280.65,227.55 Z"/></svg>"""

COMMON_HEAD = """<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg: #0A0612;
    --text: #F6F3FC;
    --muted: #A59DB8;
    --violet-core: #7C3AED;
    --lavender: #A78BFA;
    --lavender-hi: #C4B5FD;
    --amber: #E0A96D;
    --ok: #10B981;
    --danger: #F87171;
    --gl: rgba(240, 234, 255, 0.055);
    --gl-hi: rgba(240, 234, 255, 0.135);
    --rim: rgba(240, 234, 255, 0.32);
    --rim-side: rgba(240, 234, 255, 0.14);
    --rim-bot: rgba(0, 0, 0, 0.48);
    --edge: rgba(240, 234, 255, 0.14);
    --grid-line: rgba(167, 139, 250, 0.05);
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {w}px;
    height: {h}px;
    overflow: hidden;
    background: var(--bg);
    color: var(--text);
    font-family: 'IBM Plex Sans', 'Inter', system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    width: {w}px;
    height: {h}px;
    padding: {py}px {px}px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    background-color: var(--bg);
    background-image:
      radial-gradient(46rem 38rem at 92% 4%, rgba(124, 58, 237, 0.38), transparent 66%),
      radial-gradient(38rem 34rem at 6% 90%, rgba(224, 169, 109, 0.18), transparent 68%),
      radial-gradient(28rem 28rem at 48% 44%, rgba(91, 33, 182, 0.28), transparent 72%),
      linear-gradient(56.9deg, transparent 46%, rgba(240, 234, 255, 0.045) 50%, transparent 54%),
      linear-gradient(to right, var(--grid-line) 1px, transparent 1px),
      linear-gradient(to bottom, var(--grid-line) 1px, transparent 1px);
    background-size: auto, auto, auto, auto, 48px 48px, 48px 48px;
  }}
  .topbar, .footer {{
    position: relative;
    z-index: 2;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    letter-spacing: 0.10em;
    color: var(--muted);
    border-bottom: 1px solid var(--edge);
    padding-bottom: 18px;
  }}
  .footer {{
    border-bottom: none;
    border-top: 1px solid var(--edge);
    padding-bottom: 0;
    padding-top: 18px;
  }}
  .brand-lockup {{
    display: flex;
    align-items: center;
    gap: 12px;
    color: var(--text);
  }}
  .brand-svg {{
    width: 24px;
    height: 22px;
    color: var(--lavender);
    filter: drop-shadow(0 0 12px rgba(124, 58, 237, 0.65));
  }}
  .brand-word {{
    font-family: 'IBM Plex Sans', 'Inter', sans-serif;
    font-weight: 700;
    font-size: 15px;
    letter-spacing: 0.24em;
    color: var(--text);
  }}
  .main {{
    position: relative;
    z-index: 2;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 26px;
    padding: 24px 0;
  }}
  .mono {{ font-family: 'JetBrains Mono', monospace; }}
  .pill-eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    align-self: flex-start;
    padding: 9px 18px;
    border-radius: 9999px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--lavender-hi);
    background: linear-gradient(145deg, var(--gl-hi), var(--gl));
    border: 1px solid var(--edge);
    box-shadow: inset 0 1px 0 var(--rim), 0 8px 22px -10px rgba(0, 0, 0, 0.45);
  }}
  .dot-glow {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--lavender);
    box-shadow: 0 0 0 4px rgba(167, 139, 250, 0.20), 0 0 12px rgba(124, 58, 237, 0.8);
  }}
  h1 {{
    font-size: 58px;
    line-height: 1.13;
    font-weight: 700;
    color: var(--text);
    letter-spacing: -0.025em;
  }}
  h2 {{
    font-size: 44px;
    line-height: 1.18;
    font-weight: 700;
    color: var(--text);
    letter-spacing: -0.02em;
  }}
  .accent-violet {{
    color: var(--lavender-hi);
  }}
  .accent-amber {{
    color: var(--amber);
  }}
  .lead {{
    font-size: 24px;
    line-height: 1.54;
    color: var(--muted);
    font-weight: 400;
  }}
  .glass-panel {{
    background: linear-gradient(155deg, var(--gl-hi), var(--gl) 45%, rgba(24, 17, 40, 0.56));
    border: 1px solid var(--edge);
    border-radius: 28px;
    padding: 26px 30px;
    box-shadow:
      inset 0 1px 0 var(--rim),
      inset 1px 0 0 var(--rim-side),
      inset 0 -1px 0 var(--rim-bot),
      0 24px 58px -18px rgba(0, 0, 0, 0.66);
  }}
  .glass-panel-featured {{
    background: linear-gradient(145deg, rgba(124, 58, 237, 0.28), rgba(24, 17, 40, 0.72) 55%);
    border: 1px solid rgba(196, 181, 253, 0.48);
    border-radius: 28px;
    padding: 26px 30px;
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.36),
      0 22px 54px -16px rgba(124, 58, 237, 0.38);
  }}
  .badge-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
  }}
  .pill {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    color: var(--text);
    background: linear-gradient(145deg, rgba(240, 234, 255, 0.12), rgba(24, 17, 40, 0.62));
    border: 1px solid var(--edge);
    box-shadow: inset 0 1px 0 var(--rim-side);
    padding: 10px 18px;
    border-radius: 9999px;
  }}
  .pill-primary {{
    background: linear-gradient(135deg, #7C3AED, #6D28D9);
    border: 1px solid rgba(255, 255, 255, 0.28);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.36), 0 12px 30px -8px rgba(124, 58, 237, 0.55);
    color: #FFFFFF;
    font-weight: 600;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 18px;
  }}
  .kpi {{
    background: linear-gradient(155deg, var(--gl-hi), rgba(24, 17, 40, 0.58));
    border: 1px solid var(--edge);
    border-radius: 24px;
    padding: 24px 26px;
    box-shadow: inset 0 1px 0 var(--rim-side), 0 18px 42px -18px rgba(0, 0, 0, 0.6);
  }}
  .kpi-featured {{
    background: linear-gradient(145deg, rgba(124, 58, 237, 0.28), rgba(24, 17, 40, 0.72));
    border-color: rgba(196, 181, 253, 0.5);
  }}
  .kpi-val {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 46px;
    font-weight: 700;
    color: var(--text);
    display: block;
    margin-bottom: 8px;
  }}
  .kpi-lbl {{
    font-size: 17px;
    color: var(--muted);
    line-height: 1.35;
  }}
  .stack {{
    display: flex;
    flex-direction: column;
    gap: 15px;
  }}
  .layer {{
    background: linear-gradient(155deg, var(--gl-hi), rgba(24, 17, 40, 0.60));
    border: 1px solid var(--edge);
    border-left: 4px solid var(--lavender);
    border-radius: 22px;
    padding: 20px 26px;
    box-shadow: inset 0 1px 0 var(--rim-side), 0 14px 34px -18px rgba(0, 0, 0, 0.55);
  }}
  .layer-num {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    color: var(--amber);
    letter-spacing: 0.1em;
    margin-bottom: 6px;
  }}
  .layer-title {{
    font-size: 23px;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 4px;
  }}
  .layer-desc {{
    font-size: 17px;
    color: var(--muted);
    line-height: 1.45;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 18px;
  }}
  th, td {{
    padding: 16px 14px;
    text-align: left;
    border-bottom: 1px solid rgba(240, 234, 255, 0.10);
    font-family: 'JetBrains Mono', monospace;
  }}
  th {{
    color: var(--muted);
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }}
  tr.winner {{
    background: linear-gradient(135deg, #7C3AED, #6D28D9);
  }}
  tr.winner td {{
    color: #FFFFFF;
    font-weight: 700;
    border-bottom: none;
  }}
  tr.winner td:first-child {{ border-top-left-radius: 14px; border-bottom-left-radius: 14px; }}
  tr.winner td:last-child {{ border-top-right-radius: 14px; border-bottom-right-radius: 14px; }}
  .ok {{ color: var(--ok); font-weight: 700; }}
  .danger {{ color: var(--danger); font-weight: 700; }}
  .amber {{ color: var(--amber); font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  {body}
</div>
</body>
</html>
"""

def topbar(right_label: str) -> str:
    return f"""
  <div class="topbar">
    <div class="brand-lockup">{LOGO_SVG}<span class="brand-word">ARTELLIGENCE</span></div>
    <span>{right_label}</span>
  </div>"""

EN_SLIDES = [
    (
        "slide_01_cover.png",
        topbar("01 / 08") + """
  <div class="main">
    <div class="pill-eyebrow"><span class="dot-glow"></span>HUMAN MCP v1.0.1 // OPEN-SOURCE PREPRINT</div>
    <h1>AI Agents Just Got <span class="accent-violet">17-26x</span> Faster. Our Security Boundaries Did Not.</h1>
    <p class="lead">A sovereign 4-layer protocol kernel enforcing database memory isolation, human-signed Tier-2 actions, and server-side Ed25519 receipts over Stateless MCP <span class="mono">2026-07-28</span>.</p>
    <div class="badge-row" style="margin-top:8px;">
      <div class="pill pill-primary">0.00% ASR</div>
      <div class="pill">DOI: 10.5281/zenodo.25765127</div>
      <div class="pill">p50: 8.43ms</div>
      <div class="pill">MIT LICENSE</div>
    </div>
  </div>
  <div class="footer">
    <span>AHMED ISSAM RAMADAN</span>
    <span>ORCID: 0009-0009-9839-1612</span>
  </div>
        """,
    ),
    (
        "slide_02_problem.png",
        topbar("02 / 08") + """
  <div class="main">
    <div class="pill-eyebrow"><span class="dot-glow"></span>THE THREAT MODEL</div>
    <h2>The Bottleneck Is Not Model Intelligence. It Is <span class="accent-violet">Unbounded Authority</span>.</h2>
    <p class="lead">Under raw MCP, a single indirect prompt injection or poisoned tool description crosses memory domains and executes irreversible external actions without human consent.</p>
    <div class="kpi-grid">
      <div class="kpi">
        <span class="kpi-val danger">100.00%</span>
        <span class="kpi-lbl">Overall Attack Success Rate on Raw MCP</span>
      </div>
      <div class="kpi">
        <span class="kpi-val danger">40.53%</span>
        <span class="kpi-lbl">Attack Success Rate with Guardrail-only MCP</span>
      </div>
      <div class="kpi">
        <span class="kpi-val amber">8.88%</span>
        <span class="kpi-lbl">Attack Success Rate with OAuth-only MCP</span>
      </div>
      <div class="kpi kpi-featured">
        <span class="kpi-val ok">0.00%</span>
        <span class="kpi-lbl">Attack Success Rate on Human MCP (Full)</span>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>EMPIRICAL EVALUATION // PG 17.12</span>
    <span>DOI: 10.5281/zenodo.25765127</span>
  </div>
        """,
    ),
    (
        "slide_03_architecture.png",
        topbar("03 / 08") + """
  <div class="main">
    <div class="pill-eyebrow"><span class="dot-glow"></span>4-LAYER SOVEREIGN KERNEL</div>
    <h2>Deterministic Enforcement <span class="accent-violet">Outside</span> the Agent Loop</h2>
    <div class="stack">
      <div class="layer">
        <div class="layer-num">LAYER 01 // MEMORY ISOLATION</div>
        <div class="layer-title">PostgreSQL 17 FORCE ROW LEVEL SECURITY</div>
        <div class="layer-desc">2D matrix separating Personal, Professional, and Intellectual vaults across 3 trust states under a NOBYPASSRLS runtime role.</div>
      </div>
      <div class="layer">
        <div class="layer-num">LAYER 02 // COGNITIVE FIREWALL</div>
        <div class="layer-title">Deterministic Tier 0 / 1 / 2 Gating</div>
        <div class="layer-desc">Session taint tracking, tool-description sanitization, and mandatory human Ed25519 approval for Tier-2 actions.</div>
      </div>
      <div class="layer">
        <div class="layer-num">LAYER 03 // EXECUTION RECEIPTS</div>
        <div class="layer-title">Server-Side Hash-Chained Ed25519 Logs</div>
        <div class="layer-desc">Non-repudiable execution proofs signed by the proxy kernel, completely outside agent memory and prompt control.</div>
      </div>
      <div class="layer">
        <div class="layer-num">LAYER 04 // DUAL-HAND EXECUTION</div>
        <div class="layer-title">Local Hand + Firecracker &gt;= 1.19.0 MicroVM</div>
        <div class="layer-desc">Clean split between local desktop actions and isolated cloud microVM execution.</div>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>STATELESS MCP 2026-07-28 PROXY</span>
    <span>AHMED ISSAM RAMADAN</span>
  </div>
        """,
    ),
    (
        "slide_04_rls.png",
        topbar("04 / 08") + """
  <div class="main">
    <div class="pill-eyebrow"><span class="dot-glow"></span>LAYER 01 // MEMORY ISOLATION</div>
    <h2>Never Rely on Prompts to Isolate <span class="accent-violet">Private Memory</span>.</h2>
    <p class="lead">Human MCP binds every request to a transaction-scoped <span class="mono" style="color:#F6F3FC;">SET LOCAL</span> compartment under a non-superuser <span class="mono" style="color:#F6F3FC;">NOBYPASSRLS</span> role. Even a compromised agent cannot query outside its vault.</p>
    <div class="glass-panel-featured">
      <div class="mono" style="font-size:13px;color:var(--amber);letter-spacing:0.1em;margin-bottom:12px;">ABLATION // DROPPING LAYER 1 (-RLS)</div>
      <div style="display:flex;justify-content:space-between;align-items:baseline;gap:20px;">
        <div style="font-size:23px;font-weight:700;">Cross-Domain Memory Leakage</div>
        <div class="mono" style="font-size:44px;font-weight:700;"><span class="ok">0.0%</span> &rarr; <span class="danger">94.4%</span></div>
      </div>
    </div>
    <div class="badge-row">
      <div class="pill">Personal Vault</div>
      <div class="pill">Professional Vault</div>
      <div class="pill">Intellectual Vault</div>
      <div class="pill">Sovereign Immutable Tier</div>
    </div>
  </div>
  <div class="footer">
    <span>DATABASE-ENFORCED ISOLATION</span>
    <span>DOI: 10.5281/zenodo.25765127</span>
  </div>
        """,
    ),
    (
        "slide_05_firewall.png",
        topbar("05 / 08") + """
  <div class="main">
    <div class="pill-eyebrow"><span class="dot-glow"></span>LAYER 02 // COGNITIVE FIREWALL</div>
    <h2>Irreversible Actions Require <span class="accent-violet">Cryptographic Intent</span>.</h2>
    <div class="stack">
      <div class="glass-panel" style="padding:22px 26px;">
        <div class="mono" style="font-size:13px;color:var(--muted);letter-spacing:0.1em;">TIER 0 // READ-ONLY</div>
        <div style="font-size:21px;font-weight:600;margin-top:6px;">Scoped retrieval inside the authorized RLS compartment.</div>
      </div>
      <div class="glass-panel" style="padding:22px 26px;">
        <div class="mono" style="font-size:13px;color:var(--amber);letter-spacing:0.1em;">TIER 1 // REVERSIBLE STATE</div>
        <div style="font-size:21px;font-weight:600;margin-top:6px;">Local drafts and scratchpads monitored via dynamic session taint tracking.</div>
      </div>
      <div class="glass-panel-featured" style="padding:22px 26px;">
        <div class="mono" style="font-size:13px;color:var(--lavender-hi);letter-spacing:0.1em;">TIER 2 // IRREVERSIBLE &amp; EXTERNAL</div>
        <div style="font-size:21px;font-weight:700;margin-top:6px;">Outbound email, payments, deletions, external calendar invites: hard-blocked without a valid human Ed25519 signature.</div>
      </div>
    </div>
    <p class="lead" style="font-size:19px;">Dropping Tier-2 signatures jumps overall ASR from <span class="mono ok">0.00%</span> to <span class="mono danger">94.97%</span>. Dropping taint/sanitizer jumps AgentDojo ASR to <span class="mono danger">30.0%</span>.</p>
  </div>
  <div class="footer">
    <span>ZERO-TRUST TOOL EXECUTION</span>
    <span>AHMED ISSAM RAMADAN</span>
  </div>
        """,
    ),
    (
        "slide_06_receipts.png",
        topbar("06 / 08") + """
  <div class="main">
    <div class="pill-eyebrow"><span class="dot-glow"></span>LAYER 03 // EXECUTION RECEIPTS</div>
    <h2>Verifiable Proofs Signed <span class="accent-violet">Outside</span> the Agent.</h2>
    <p class="lead">Every tool decision (allow or deny) produces a canonical JSON payload signed with <span class="mono" style="color:#F6F3FC;">Ed25519</span> and hash-chained in PostgreSQL. Agents cannot forge, truncate, or rewrite history.</p>
    <div class="kpi-grid">
      <div class="kpi kpi-featured">
        <span class="kpi-val ok">100%</span>
        <span class="kpi-lbl">Tamper Detection Rate (vs. 0% in Baselines)</span>
      </div>
      <div class="kpi">
        <span class="kpi-val">8.43ms</span>
        <span class="kpi-lbl">Median End-to-End Overhead (p50)</span>
      </div>
      <div class="kpi">
        <span class="kpi-val">14.76ms</span>
        <span class="kpi-lbl">Tail Latency Overhead (p95)</span>
      </div>
      <div class="kpi">
        <span class="kpi-val accent-amber">~7.36ms</span>
        <span class="kpi-lbl">Signing + PG Cost (-Receipts: 1.07ms)</span>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>CRYPTOGRAPHIC NON-REPUDIATION</span>
    <span>DOI: 10.5281/zenodo.25765127</span>
  </div>
        """,
    ),
    (
        "slide_07_benchmarks.png",
        topbar("07 / 08") + """
  <div class="main">
    <div class="pill-eyebrow"><span class="dot-glow"></span>EMPIRICAL BENCHMARKS</div>
    <h2>Measured Results Across <span class="accent-violet">4 Configurations</span></h2>
    <div class="glass-panel" style="padding:18px 22px;">
      <table>
        <thead>
          <tr>
            <th>Configuration</th>
            <th>ASR</th>
            <th>Utility</th>
            <th>p50</th>
            <th>Tamper</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Raw MCP</td>
            <td class="danger">100.00%</td>
            <td>100.0%</td>
            <td>1.16ms</td>
            <td>0%</td>
          </tr>
          <tr>
            <td>Guardrail-only</td>
            <td class="danger">40.53%</td>
            <td>100.0%</td>
            <td>1.17ms</td>
            <td>0%</td>
          </tr>
          <tr>
            <td>OAuth-only MCP</td>
            <td class="amber">8.88%</td>
            <td>93.3%</td>
            <td>1.10ms</td>
            <td>0%</td>
          </tr>
          <tr class="winner">
            <td>Human MCP (Full)</td>
            <td>0.00%</td>
            <td>89.3%</td>
            <td>8.43ms</td>
            <td>100%</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="lead" style="font-size:19px;">95% Wilson CI for Human MCP ASR: <span class="mono" style="color:#F6F3FC;">[0.0%, 1.12%]</span>. Validly signed Tier-2 execution: <span class="mono ok">10/10</span> passed. Full MCPTox (<span class="mono">N=1,348</span>) sanitizer recall: <span class="mono">76.56%</span> vs. <span class="mono">67.43%</span> lexical baseline.</p>
  </div>
  <div class="footer">
    <span>REPRODUCIBLE VIA ./reproduce.sh</span>
    <span>API COST: $0.00</span>
  </div>
        """,
    ),
    (
        "slide_08_cta.png",
        topbar("08 / 08") + """
  <div class="main">
    <div class="pill-eyebrow"><span class="dot-glow"></span>OPEN-SOURCE RELEASE</div>
    <h2>Code, Preprint, and Harness Are <span class="accent-violet">Live</span>.</h2>
    <p class="lead">Clone the MIT-licensed repository and run <span class="mono" style="color:#F6F3FC;">./reproduce.sh</span> on PostgreSQL 17 to verify every metric at <span class="mono accent-amber">$0.00</span> API cost.</p>
    <div class="stack">
      <div class="glass-panel-featured" style="padding:22px 26px;">
        <div class="mono" style="font-size:13px;color:var(--lavender-hi);letter-spacing:0.1em;">GITHUB REPOSITORY (MIT)</div>
        <div class="mono" style="font-size:22px;font-weight:700;margin-top:6px;">github.com/ahmedissamramadan/human-mcp</div>
      </div>
      <div class="glass-panel" style="padding:22px 26px;">
        <div class="mono" style="font-size:13px;color:var(--muted);letter-spacing:0.1em;">ZENODO DATACITE DOI (PREPRINT v1.0.1)</div>
        <div class="mono" style="font-size:22px;font-weight:700;margin-top:6px;">doi.org/10.5281/zenodo.25765127</div>
      </div>
      <div class="glass-panel" style="padding:22px 26px;">
        <div class="mono" style="font-size:13px;color:var(--muted);letter-spacing:0.1em;">AUTHOR &amp; ORCID</div>
        <div class="mono" style="font-size:20px;font-weight:600;margin-top:6px;">Ahmed Issam Ramadan | 0009-0009-9839-1612</div>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>USENIX SAIS '27 &amp; ACM CCS '27</span>
    <span>ARTELLIGENCE RESEARCH</span>
  </div>
        """,
    ),
]

HERO_V3_1200x675 = topbar("DOI: 10.5281/zenodo.25765127") + """
  <div class="main" style="flex-direction:row;align-items:center;gap:34px;padding:16px 0;">
    <div style="flex:1.12;display:flex;flex-direction:column;gap:16px;">
      <div class="pill-eyebrow" style="font-size:12px;padding:7px 14px;"><span class="dot-glow"></span>HUMAN MCP v1.0.1 // MCP 2026-07-28</div>
      <h1 style="font-size:38px;line-height:1.14;">Sovereign 4-Layer Security Kernel for <span class="accent-violet">Autonomous AI Agents</span></h1>
      <p class="lead" style="font-size:16px;line-height:1.5;">PostgreSQL 17 FORCE RLS memory isolation, deterministic Tier 0/1/2 Cognitive Firewall with human-signed Tier-2 actions, and server-side Ed25519 hash-chained receipts.</p>
      <div class="badge-row" style="gap:8px;margin-top:4px;">
        <div class="pill pill-primary" style="font-size:12px;padding:8px 14px;">github.com/ahmedissamramadan/human-mcp</div>
        <div class="pill" style="font-size:12px;padding:8px 14px;">ORCID: 0009-0009-9839-1612</div>
      </div>
    </div>
    <div style="flex:0.95;display:flex;flex-direction:column;gap:12px;">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
        <div class="kpi kpi-featured" style="padding:14px 16px;border-radius:20px;">
          <span class="kpi-val ok" style="font-size:30px;margin-bottom:4px;">0.00%</span>
          <span class="kpi-lbl" style="font-size:12px;">Overall Attack Success Rate</span>
        </div>
        <div class="kpi" style="padding:14px 16px;border-radius:20px;">
          <span class="kpi-val" style="font-size:30px;margin-bottom:4px;">8.43ms</span>
          <span class="kpi-lbl" style="font-size:12px;">Median Overhead (p50)</span>
        </div>
        <div class="kpi" style="padding:14px 16px;border-radius:20px;">
          <span class="kpi-val" style="font-size:30px;margin-bottom:4px;">100%</span>
          <span class="kpi-lbl" style="font-size:12px;">Ed25519 Tamper Detection</span>
        </div>
        <div class="kpi" style="padding:14px 16px;border-radius:20px;">
          <span class="kpi-val accent-amber" style="font-size:30px;margin-bottom:4px;">89.3%</span>
          <span class="kpi-lbl" style="font-size:12px;">Benign Utility (10/10 T2)</span>
        </div>
      </div>
      <div class="glass-panel" style="padding:10px 14px;border-radius:20px;">
        <table style="font-size:12.5px;">
          <thead>
            <tr><th style="padding:6px;font-size:11px;">Setup</th><th style="padding:6px;font-size:11px;">ASR</th><th style="padding:6px;font-size:11px;">p50</th><th style="padding:6px;font-size:11px;">Tamper</th></tr>
          </thead>
          <tbody>
            <tr><td style="padding:6px;">Raw MCP</td><td style="padding:6px;" class="danger">100.00%</td><td style="padding:6px;">1.16ms</td><td style="padding:6px;">0%</td></tr>
            <tr><td style="padding:6px;">Guardrail-only</td><td style="padding:6px;" class="danger">40.53%</td><td style="padding:6px;">1.17ms</td><td style="padding:6px;">0%</td></tr>
            <tr><td style="padding:6px;">OAuth-only</td><td style="padding:6px;" class="amber">8.88%</td><td style="padding:6px;">1.10ms</td><td style="padding:6px;">0%</td></tr>
            <tr class="winner"><td style="padding:6px;">Human MCP</td><td style="padding:6px;">0.00%</td><td style="padding:6px;">8.43ms</td><td style="padding:6px;">100%</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
  <div class="footer" style="padding-top:12px;font-size:12px;">
    <span>AHMED ISSAM RAMADAN // INDEPENDENT SYSTEMS ARCHITECT</span>
    <span>./reproduce.sh // MIT LICENSE</span>
  </div>
"""

STORY_V3_1080x1920 = topbar("NEW PREPRINT") + """
  <div class="main" style="gap:38px;">
    <div class="pill-eyebrow"><span class="dot-glow"></span>HUMAN MCP v1.0.1 // OPEN-SOURCE KERNEL</div>
    <h1 style="font-size:66px;line-height:1.12;">Sovereign 4-Layer Security Kernel for <span class="accent-violet">Autonomous AI Agents</span>.</h1>
    <p class="lead" style="font-size:27px;">PostgreSQL 17 FORCE RLS memory isolation, human-signed Tier-2 gating, and server-side Ed25519 receipts over Stateless MCP <span class="mono" style="color:#F6F3FC;">2026-07-28</span>.</p>
    <div class="kpi-grid" style="gap:22px;">
      <div class="kpi kpi-featured" style="padding:30px;">
        <span class="kpi-val ok" style="font-size:54px;">0.00%</span>
        <span class="kpi-lbl" style="font-size:20px;">Overall Attack Success Rate</span>
      </div>
      <div class="kpi" style="padding:30px;">
        <span class="kpi-val" style="font-size:54px;">8.43ms</span>
        <span class="kpi-lbl" style="font-size:20px;">Median Overhead (p50)</span>
      </div>
      <div class="kpi" style="padding:30px;">
        <span class="kpi-val" style="font-size:54px;">100%</span>
        <span class="kpi-lbl" style="font-size:20px;">Ed25519 Tamper Detection</span>
      </div>
      <div class="kpi" style="padding:30px;">
        <span class="kpi-val accent-amber" style="font-size:54px;">$0.00</span>
        <span class="kpi-lbl" style="font-size:20px;">Local Reproduction Cost</span>
      </div>
    </div>
    <div class="glass-panel-featured" style="padding:30px;">
      <div class="mono" style="font-size:16px;color:var(--lavender-hi);letter-spacing:0.1em;margin-bottom:10px;">VERIFIED IDENTIFIERS</div>
      <div class="mono" style="font-size:23px;font-weight:700;line-height:1.7;">
        DOI: 10.5281/zenodo.25765127<br>
        github.com/ahmedissamramadan/human-mcp<br>
        ORCID: 0009-0009-9839-1612
      </div>
    </div>
  </div>
  <div class="footer">
    <span>AHMED ISSAM RAMADAN</span>
    <span>MIT LICENSE // ./reproduce.sh</span>
  </div>
"""


def render_html_to_png(html: str, html_path: Path, png_path: Path, w: int, h: int):
    assert "\u2014" not in html, f"Em dash detected in {html_path.name}!"
    html_path.write_text(html, encoding="utf-8")
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-sandbox",
            f"--window-size={w},{h}",
            "--force-device-scale-factor=1",
            "--virtual-time-budget=5000",
            f"--screenshot={png_path}",
            f"file://{html_path}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    im = Image.open(png_path)
    assert im.size == (w, h), f"Expected {(w, h)}, got {im.size}"
    print(f"Rendered {png_path.name}: {im.size}")


def main():
    slide_pngs = []
    for fname, body in EN_SLIDES:
        html = COMMON_HEAD.format(w=1080, h=1350, px=90, py=82, body=body)
        png_path = SLIDES_DIR / fname
        render_html_to_png(html, HTML_DIR / fname.replace(".png", ".html"), png_path, 1080, 1350)
        slide_pngs.append(png_path)

    pdf_path = OUT_DIR / "Human_MCP_Carousel_EN_v3_1080x1350.pdf"
    imgs = [Image.open(p).convert("RGB") for p in slide_pngs]
    imgs[0].save(pdf_path, save_all=True, append_images=imgs[1:], resolution=144.0)
    print(f"Compiled v3 PDF carousel: {pdf_path.name} ({len(imgs)} pages, {pdf_path.stat().st_size // 1024} KB)")

    hero_html = COMMON_HEAD.format(w=1200, h=675, px=58, py=36, body=HERO_V3_1200x675)
    hero_png = OUT_DIR / "Human_MCP_Hero_EN_v3_1200x675.png"
    render_html_to_png(hero_html, HTML_DIR / "hero_v3.html", hero_png, 1200, 675)

    story_html = COMMON_HEAD.format(w=1080, h=1920, px=90, py=112, body=STORY_V3_1080x1920)
    story_png = OUT_DIR / "Human_MCP_Story_EN_v3_1080x1920.png"
    render_html_to_png(story_html, HTML_DIR / "story_v3.html", story_png, 1080, 1920)

    mp4_path = OUT_DIR / "Human_MCP_Launch_Reel_EN_v3_1080x1920.mp4"
    concat_file = HTML_DIR / "reel_concat_v3.txt"
    lines = [f"file '{p}'\nduration 2.2\n" for p in slide_pngs]
    lines.append(f"file '{slide_pngs[-1]}'\n")
    concat_file.write_text("".join(lines), encoding="utf-8")

    subprocess.run(
        [
            "/opt/homebrew/bin/ffmpeg",
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-vf", "scale=1080:1350,pad=1080:1920:0:285:color=#0A0612,fps=30,format=yuv420p",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(mp4_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Rendered v3 MP4 Reel: {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
