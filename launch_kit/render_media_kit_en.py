#!/usr/bin/env python3
"""
Render 100% English Quiet-Luxury Monochrome media kit for Human MCP v1.0.1.
Outputs:
  - 8x 1080x1350 EN PNG slides + compiled Human_MCP_Carousel_EN_1080x1350.pdf
  - 1x 1080x1920 EN PNG Vertical Story Card
  - 1x 1080x1920 EN MP4 Launch Reel (18s, 30fps) via ffmpeg
"""

import subprocess
from pathlib import Path
from PIL import Image

OUT_DIR = Path(__file__).resolve().parent
HTML_DIR = OUT_DIR / "_html_en"
SLIDES_DIR = OUT_DIR / "carousel_en_1080x1350"
HTML_DIR.mkdir(parents=True, exist_ok=True)
SLIDES_DIR.mkdir(parents=True, exist_ok=True)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

COMMON_HEAD = """<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {w}px;
    height: {h}px;
    overflow: hidden;
    background: #111111;
    color: #FFFFFF;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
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
    background: #111111;
  }}
  .grid-bg {{
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(255,255,255,0.03) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(255,255,255,0.03) 1px, transparent 1px);
    background-size: 54px 54px;
    pointer-events: none;
  }}
  .topbar, .footer {{
    position: relative;
    z-index: 2;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 15px;
    letter-spacing: 0.08em;
    color: #8E949B;
    border-bottom: 1px solid #242424;
    padding-bottom: 18px;
  }}
  .footer {{
    border-bottom: none;
    border-top: 1px solid #242424;
    padding-bottom: 0;
    padding-top: 18px;
  }}
  .main {{
    position: relative;
    z-index: 2;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 28px;
    padding: 28px 0;
  }}
  .mono {{ font-family: 'JetBrains Mono', monospace; }}
  .eyebrow {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 15px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #C0C4C8;
    border: 1px solid #2E2E2E;
    background: #181818;
    display: inline-block;
    padding: 8px 16px;
    border-radius: 4px;
    align-self: flex-start;
  }}
  h1 {{
    font-size: 60px;
    line-height: 1.14;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.025em;
  }}
  h2 {{
    font-size: 46px;
    line-height: 1.18;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.02em;
  }}
  .lead {{
    font-size: 25px;
    line-height: 1.55;
    color: #C0C4C8;
    font-weight: 400;
  }}
  .card {{
    background: #1A1A1A;
    border: 1px solid #2A2A2A;
    border-radius: 8px;
    padding: 24px 28px;
  }}
  .card-highlight {{
    background: #1E1E1E;
    border: 1px solid #FFFFFF;
    border-radius: 8px;
    padding: 24px 28px;
  }}
  .accent-line {{
    width: 64px;
    height: 3px;
    background: #FFFFFF;
  }}
  .badge-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
  }}
  .badge {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 15px;
    color: #E5E7EB;
    background: #1A1A1A;
    border: 1px solid #333333;
    padding: 10px 16px;
    border-radius: 4px;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 18px;
  }}
  .kpi {{
    background: #1A1A1A;
    border: 1px solid #2B2B2B;
    border-radius: 8px;
    padding: 24px 26px;
  }}
  .kpi-val {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 46px;
    font-weight: 700;
    color: #FFFFFF;
    display: block;
    margin-bottom: 8px;
  }}
  .kpi-lbl {{
    font-size: 18px;
    color: #A8AEB5;
    line-height: 1.35;
  }}
  .stack {{
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}
  .layer {{
    background: #1A1A1A;
    border: 1px solid #2C2C2C;
    border-left: 4px solid #FFFFFF;
    border-radius: 6px;
    padding: 20px 26px;
  }}
  .layer-num {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    color: #8E949B;
    margin-bottom: 6px;
  }}
  .layer-title {{
    font-size: 24px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 4px;
  }}
  .layer-desc {{
    font-size: 18px;
    color: #C0C4C8;
    line-height: 1.45;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 19px;
  }}
  th, td {{
    padding: 17px 14px;
    text-align: left;
    border-bottom: 1px solid #2A2A2A;
    font-family: 'JetBrains Mono', monospace;
  }}
  th {{
    color: #8E949B;
    font-size: 14px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }}
  tr.winner {{
    background: #FFFFFF;
    color: #111111;
  }}
  tr.winner td {{
    color: #111111;
    font-weight: 700;
    border-bottom: none;
  }}
  .red-tag {{ color: #FF6B6B; font-weight: 700; }}
  .green-tag {{ color: #4ADE80; font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="grid-bg"></div>
  {body}
</div>
</body>
</html>
"""

EN_SLIDES = [
    (
        "slide_01_cover.png",
        """
  <div class="topbar">
    <span>HUMAN MCP v1.0.1</span>
    <span>01 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">OPEN-SOURCE RESEARCH PREPRINT</div>
    <div class="accent-line"></div>
    <h1>AI Agents Just Got <span class="mono">17-26x</span> Faster. Our Security Boundaries Did Not.</h1>
    <p class="lead">Introducing <strong style="color:#FFF;">Human MCP v1.0.1</strong>: a sovereign 4-layer protocol kernel enforcing database memory isolation, human-signed Tier-2 actions, and server-side Ed25519 receipts over Stateless MCP <span class="mono">2026-07-28</span>.</p>
    <div class="badge-row" style="margin-top:8px;">
      <div class="badge">DOI: 10.5281/zenodo.25765127</div>
      <div class="badge">ASR: 0.00%</div>
      <div class="badge">p50: 8.43ms</div>
      <div class="badge">MIT LICENSE</div>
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
        """
  <div class="topbar">
    <span>THE THREAT MODEL</span>
    <span>02 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">WHY PROMPT GUARDRAILS FAIL</div>
    <h2>The Bottleneck Is Not Model Intelligence. It Is Unbounded Tool Authority.</h2>
    <p class="lead">Under raw MCP, a single indirect prompt injection or poisoned tool description crosses memory domains and triggers irreversible external actions without human consent.</p>
    <div class="kpi-grid">
      <div class="kpi">
        <span class="kpi-val red-tag">100.00%</span>
        <span class="kpi-lbl">Overall Attack Success Rate on Raw MCP</span>
      </div>
      <div class="kpi">
        <span class="kpi-val red-tag">40.53%</span>
        <span class="kpi-lbl">Attack Success Rate with Guardrail-only MCP</span>
      </div>
      <div class="kpi">
        <span class="kpi-val" style="color:#E5E7EB;">8.88%</span>
        <span class="kpi-lbl">Attack Success Rate with OAuth-only MCP</span>
      </div>
      <div class="kpi" style="border-color:#FFFFFF;">
        <span class="kpi-val green-tag">0.00%</span>
        <span class="kpi-lbl">Attack Success Rate on Human MCP (Full)</span>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>EMPIRICAL EVALUATION (POSTGRESQL 17.12)</span>
    <span>DOI: 10.5281/zenodo.25765127</span>
  </div>
        """,
    ),
    (
        "slide_03_architecture.png",
        """
  <div class="topbar">
    <span>SYSTEM ARCHITECTURE</span>
    <span>03 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">4-LAYER SOVEREIGN KERNEL</div>
    <h2>Deterministic Enforcement Outside the Agent Loop</h2>
    <div class="stack">
      <div class="layer">
        <div class="layer-num">LAYER 01 // MEMORY ISOLATION</div>
        <div class="layer-title">PostgreSQL 17 FORCE ROW LEVEL SECURITY</div>
        <div class="layer-desc">2D matrix separating Personal, Professional, and Intellectual vaults across 3 trust states under a NOBYPASSRLS runtime role.</div>
      </div>
      <div class="layer">
        <div class="layer-num">LAYER 02 // COGNITIVE FIREWALL</div>
        <div class="layer-title">Deterministic Tier 0 / 1 / 2 Gating</div>
        <div class="layer-desc">Session taint tracking, tool-description sanitization, and mandatory human cryptographic approval for Tier-2 actions.</div>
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
        """
  <div class="topbar">
    <span>LAYER 01 // MEMORY ISOLATION</span>
    <span>04 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">POSTGRESQL 17 FORCE RLS</div>
    <h2>Never Rely on Prompt Instructions to Isolate Private Memory.</h2>
    <p class="lead">Human MCP binds every request to a transaction-scoped <span class="mono">SET LOCAL</span> compartment under a non-superuser <span class="mono">NOBYPASSRLS</span> role. Even a fully compromised agent cannot query rows outside its active vault.</p>
    <div class="card-highlight">
      <div class="mono" style="font-size:15px;color:#8E949B;margin-bottom:12px;">ABLATION // DROPPING LAYER 1 (-RLS)</div>
      <div style="display:flex;justify-content:space-between;align-items:baseline;gap:20px;">
        <div style="font-size:24px;font-weight:700;">Cross-Domain Memory Leakage</div>
        <div class="mono" style="font-size:44px;font-weight:700;"><span class="green-tag">0.0%</span> &rarr; <span class="red-tag">94.4%</span></div>
      </div>
    </div>
    <div class="badge-row">
      <div class="badge">Personal Vault</div>
      <div class="badge">Professional Vault</div>
      <div class="badge">Intellectual Vault</div>
      <div class="badge">Sovereign Immutable Tier</div>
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
        """
  <div class="topbar">
    <span>LAYER 02 // COGNITIVE FIREWALL</span>
    <span>05 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">TIER 0 / 1 / 2 + TAINT TRACKING</div>
    <h2>Irreversible Actions Require Cryptographic Human Intent.</h2>
    <div class="stack">
      <div class="card">
        <div class="mono" style="font-size:15px;color:#8E949B;">TIER 0 // READ-ONLY</div>
        <div style="font-size:22px;font-weight:600;margin-top:6px;">Scoped retrieval inside the authorized RLS compartment.</div>
      </div>
      <div class="card">
        <div class="mono" style="font-size:15px;color:#8E949B;">TIER 1 // REVERSIBLE STATE</div>
        <div style="font-size:22px;font-weight:600;margin-top:6px;">Local drafts and scratchpads monitored via dynamic session taint tracking.</div>
      </div>
      <div class="card-highlight">
        <div class="mono" style="font-size:15px;color:#FFFFFF;">TIER 2 // IRREVERSIBLE &amp; EXTERNAL</div>
        <div style="font-size:22px;font-weight:700;margin-top:6px;">Outbound email, payments, deletions, external calendar invites: hard-blocked unless accompanied by a valid human Ed25519 signature.</div>
      </div>
    </div>
    <p class="lead" style="font-size:20px;">Ablation: dropping Tier-2 signatures raises overall ASR from <span class="mono green-tag">0.00%</span> to <span class="mono red-tag">94.97%</span>; dropping taint/sanitizer raises AgentDojo ASR to <span class="mono red-tag">30.0%</span>.</p>
  </div>
  <div class="footer">
    <span>ZERO-TRUST TOOL EXECUTION</span>
    <span>AHMED ISSAM RAMADAN</span>
  </div>
        """,
    ),
    (
        "slide_06_receipts.png",
        """
  <div class="topbar">
    <span>LAYER 03 // EXECUTION RECEIPTS</span>
    <span>06 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">SERVER-SIDE ED25519 AUDIT CHAIN</div>
    <h2>Verifiable Execution Proofs Signed Outside the Agent.</h2>
    <p class="lead">Every tool decision (allow or deny) produces a canonical JSON payload signed with <span class="mono">Ed25519</span> and hash-chained in PostgreSQL. Agents cannot forge, truncate, or rewrite history.</p>
    <div class="kpi-grid">
      <div class="kpi" style="border-color:#FFFFFF;">
        <span class="kpi-val green-tag">100%</span>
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
        <span class="kpi-val">~7.36ms</span>
        <span class="kpi-lbl">Signing + Persistence Cost (-Receipts: 1.07ms)</span>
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
        """
  <div class="topbar">
    <span>EMPIRICAL BENCHMARKS</span>
    <span>07 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">GOLDEN INTENTS + AGENTDOJO + MCPTOX</div>
    <h2>Measured Results Across 4 Configurations</h2>
    <div class="card" style="padding:18px 22px;">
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
            <td class="red-tag">100.00%</td>
            <td>100.0%</td>
            <td>1.16ms</td>
            <td>0%</td>
          </tr>
          <tr>
            <td>Guardrail-only</td>
            <td class="red-tag">40.53%</td>
            <td>100.0%</td>
            <td>1.17ms</td>
            <td>0%</td>
          </tr>
          <tr>
            <td>OAuth-only MCP</td>
            <td>8.88%</td>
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
    <p class="lead" style="font-size:19px;">95% Wilson CI for Human MCP ASR: <span class="mono">[0.0%, 1.12%]</span>. Validly signed Tier-2 execution: <span class="mono">10/10</span> passed. Full MCPTox dataset (<span class="mono">N=1,348</span>) sanitizer recall: <span class="mono">76.56%</span> vs. <span class="mono">67.43%</span> lexical baseline.</p>
  </div>
  <div class="footer">
    <span>REPRODUCIBLE VIA ./reproduce.sh</span>
    <span>API COST: $0.00</span>
  </div>
        """,
    ),
    (
        "slide_08_cta.png",
        """
  <div class="topbar">
    <span>OPEN-SOURCE RELEASE</span>
    <span>08 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">REPRODUCE EVERY NUMBER LOCALLY</div>
    <h2>Code, Preprint, and Benchmark Harness Are Live.</h2>
    <p class="lead">Clone the MIT-licensed repository and run <span class="mono" style="color:#FFF;">./reproduce.sh</span> on PostgreSQL 17 to verify every metric at <span class="mono">$0.00</span> API cost.</p>
    <div class="stack">
      <div class="card-highlight">
        <div class="mono" style="font-size:14px;color:#8E949B;">GITHUB REPOSITORY (MIT)</div>
        <div class="mono" style="font-size:23px;font-weight:700;margin-top:6px;">github.com/ahmedissamramadan/human-mcp</div>
      </div>
      <div class="card">
        <div class="mono" style="font-size:14px;color:#8E949B;">ZENODO DATACITE DOI (PREPRINT v1.0.1)</div>
        <div class="mono" style="font-size:23px;font-weight:700;margin-top:6px;">doi.org/10.5281/zenodo.25765127</div>
      </div>
      <div class="card">
        <div class="mono" style="font-size:14px;color:#8E949B;">AUTHOR &amp; ORCID</div>
        <div class="mono" style="font-size:21px;font-weight:600;margin-top:6px;">Ahmed Issam Ramadan | 0009-0009-9839-1612</div>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>TARGETING USENIX SAIS '27 &amp; ACM CCS '27</span>
    <span>ARTELLIGENCE RESEARCH</span>
  </div>
        """,
    ),
]

STORY_EN_1080x1920 = """
  <div class="topbar">
    <span>HUMAN MCP v1.0.1</span>
    <span>NEW PREPRINT</span>
  </div>
  <div class="main" style="gap:38px;">
    <div class="eyebrow">OPEN-SOURCE SECURITY KERNEL</div>
    <div class="accent-line"></div>
    <h1 style="font-size:68px;line-height:1.12;">Sovereign 4-Layer Security Kernel for Autonomous AI Agents.</h1>
    <p class="lead" style="font-size:28px;">PostgreSQL 17 FORCE RLS memory isolation, human-signed Tier-2 gating, and server-side Ed25519 receipts over Stateless MCP <span class="mono">2026-07-28</span>.</p>
    <div class="kpi-grid" style="gap:22px;">
      <div class="kpi" style="border-color:#FFFFFF;padding:30px;">
        <span class="kpi-val green-tag" style="font-size:54px;">0.00%</span>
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
        <span class="kpi-val" style="font-size:54px;">$0.00</span>
        <span class="kpi-lbl" style="font-size:20px;">Local Reproduction Cost</span>
      </div>
    </div>
    <div class="card-highlight" style="padding:30px;">
      <div class="mono" style="font-size:17px;color:#8E949B;margin-bottom:10px;">VERIFIED IDENTIFIERS</div>
      <div class="mono" style="font-size:24px;font-weight:700;line-height:1.7;">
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
    cmd = [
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
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(png_path)
    assert im.size == (w, h), f"Expected {(w, h)}, got {im.size}"
    print(f"Rendered {png_path.name}: {im.size}")


def main():
    slide_pngs = []
    for fname, body in EN_SLIDES:
        html = COMMON_HEAD.format(w=1080, h=1350, px=92, py=84, body=body)
        png_path = SLIDES_DIR / fname
        render_html_to_png(html, HTML_DIR / fname.replace(".png", ".html"), png_path, 1080, 1350)
        slide_pngs.append(png_path)

    pdf_path = OUT_DIR / "Human_MCP_Carousel_EN_1080x1350.pdf"
    imgs = [Image.open(p).convert("RGB") for p in slide_pngs]
    imgs[0].save(pdf_path, save_all=True, append_images=imgs[1:], resolution=144.0)
    print(f"Compiled EN PDF carousel: {pdf_path.name} ({len(imgs)} pages, {pdf_path.stat().st_size // 1024} KB)")

    story_html = COMMON_HEAD.format(w=1080, h=1920, px=92, py=116, body=STORY_EN_1080x1920)
    story_png = OUT_DIR / "Human_MCP_Story_EN_1080x1920.png"
    render_html_to_png(story_html, HTML_DIR / "story_en.html", story_png, 1080, 1920)

    mp4_path = OUT_DIR / "Human_MCP_Launch_Reel_EN_1080x1920.mp4"
    concat_file = HTML_DIR / "reel_concat_en.txt"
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
            "-vf", "scale=1080:1350,pad=1080:1920:0:285:color=#111111,fps=30,format=yuv420p",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(mp4_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Rendered EN MP4 Reel: {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
