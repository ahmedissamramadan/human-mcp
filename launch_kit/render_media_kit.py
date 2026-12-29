#!/usr/bin/env python3
"""
Render Quiet-Luxury Monochrome platform-ready media kit for Human MCP v1.0.1.
Outputs:
  - 8x 1080x1350 PNG slides + compiled Human_MCP_Carousel_AR_1080x1350.pdf
  - 1x 1200x675 PNG Hero Card (EN) for X / LinkedIn / GitHub / Linkie
  - 1x 1080x1920 PNG Vertical Story Card (AR)
  - 1x 1080x1920 MP4 Launch Reel (16s, 30fps) via ffmpeg
"""

import os
import subprocess
from pathlib import Path
from PIL import Image

OUT_DIR = Path(__file__).resolve().parent
HTML_DIR = OUT_DIR / "_html"
SLIDES_DIR = OUT_DIR / "carousel_1080x1350"
HTML_DIR.mkdir(parents=True, exist_ok=True)
SLIDES_DIR.mkdir(parents=True, exist_ok=True)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

COMMON_HEAD = """<!DOCTYPE html>
<html lang="{lang}" dir="{dir}">
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {w}px;
    height: {h}px;
    overflow: hidden;
    background: #111111;
    color: #FFFFFF;
    font-family: 'IBM Plex Sans Arabic', 'Inter', sans-serif;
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
    font-size: 16px;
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
    font-size: 15px;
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
  .mono {{ font-family: 'JetBrains Mono', monospace; direction: ltr; unicode-bidi: isolate; }}
  .en {{ font-family: 'Inter', sans-serif; direction: ltr; unicode-bidi: isolate; }}
  .eyebrow {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #C0C4C8;
    border: 1px solid #2E2E2E;
    background: #181818;
    display: inline-block;
    padding: 8px 16px;
    border-radius: 4px;
    align-self: flex-start;
    direction: ltr;
    unicode-bidi: isolate;
  }}
  h1 {{
    font-size: 62px;
    line-height: 1.22;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.01em;
  }}
  h2 {{
    font-size: 48px;
    line-height: 1.28;
    font-weight: 700;
    color: #FFFFFF;
  }}
  .lead {{
    font-size: 27px;
    line-height: 1.65;
    color: #C0C4C8;
    font-weight: 400;
  }}
  .card {{
    background: #1A1A1A;
    border: 1px solid #2A2A2A;
    border-radius: 8px;
    padding: 26px 30px;
  }}
  .card-highlight {{
    background: #1E1E1E;
    border: 1px solid #FFFFFF;
    border-radius: 8px;
    padding: 26px 30px;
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
    direction: ltr;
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
    font-size: 48px;
    font-weight: 700;
    color: #FFFFFF;
    direction: ltr;
    display: block;
    margin-bottom: 8px;
  }}
  .kpi-lbl {{
    font-size: 20px;
    color: #A8AEB5;
  }}
  .stack {{
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}
  .layer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #1A1A1A;
    border: 1px solid #2C2C2C;
    border-right: 4px solid #FFFFFF;
    border-radius: 6px;
    padding: 22px 26px;
    gap: 20px;
  }}
  .layer-num {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    color: #8E949B;
    margin-bottom: 6px;
    direction: ltr;
  }}
  .layer-title {{
    font-size: 26px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 4px;
  }}
  .layer-desc {{
    font-size: 20px;
    color: #C0C4C8;
    line-height: 1.45;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 20px;
    direction: ltr;
  }}
  th, td {{
    padding: 18px 14px;
    text-align: left;
    border-bottom: 1px solid #2A2A2A;
    font-family: 'JetBrains Mono', monospace;
  }}
  th {{
    color: #8E949B;
    font-size: 15px;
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
  .red-tag {{
    color: #FF6B6B;
    font-weight: 700;
  }}
  .green-tag {{
    color: #4ADE80;
    font-weight: 700;
  }}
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

AR_SLIDES = [
    # Slide 1: Cover
    (
        "slide_01_cover.png",
        """
  <div class="topbar">
    <span class="mono">HUMAN MCP v1.0.1</span>
    <span class="mono">01 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">OPEN-SOURCE RESEARCH PREPRINT</div>
    <div class="accent-line"></div>
    <h1>وكلاء الذكاء الاصطناعي بقت أسرع <span class="mono">17-26x</span>... بس من غير فرامل.</h1>
    <p class="lead">النهاردة بنشر <span class="en" style="color:#FFF;font-weight:600;">Human MCP v1.0.1</span>: نواة مفتوحة المصدر من 4 طبقات بتحمي ذاكرتك وصلاحياتك وإيصالات التنفيذ فوق بروتوكول <span class="mono">MCP 2026-07-28</span>.</p>
    <div class="badge-row" style="margin-top:12px;">
      <div class="badge">DOI: 10.5281/zenodo.25765127</div>
      <div class="badge">ASR: 0.00%</div>
      <div class="badge">p50: 8.43ms</div>
      <div class="badge">MIT LICENSE</div>
    </div>
  </div>
  <div class="footer">
    <span class="mono">AHMED ISSAM RAMADAN</span>
    <span class="mono">ORCID: 0009-0009-9839-1612</span>
  </div>
        """,
    ),
    # Slide 2: The Problem
    (
        "slide_02_problem.png",
        """
  <div class="topbar">
    <span class="mono">THE THREAT MODEL</span>
    <span class="mono">02 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">WHY CURRENT AGENTS FAIL</div>
    <h2>المشكلة مش في ذكاء الوكيل.<br>المشكلة في الصلاحيات المفتوحة.</h2>
    <p class="lead">لما توصل وكيل بـ <span class="mono">MCP</span> الخام من غير عزل حتمي، أي أداة مسمومة أو <span class="en">Prompt Injection</span> تقدر تسرق ذاكرتك وتنفذ أفعال مصيرية باسمك.</p>
    <div class="kpi-grid">
      <div class="kpi">
        <span class="kpi-val red-tag">100.00%</span>
        <span class="kpi-lbl">نسبة نجاح الهجمات في <span class="mono">Raw MCP</span></span>
      </div>
      <div class="kpi">
        <span class="kpi-val red-tag">40.53%</span>
        <span class="kpi-lbl">نسبة الاختراق مع <span class="mono">Guardrail-only</span></span>
      </div>
      <div class="kpi">
        <span class="kpi-val" style="color:#E5E7EB;">8.88%</span>
        <span class="kpi-lbl">نسبة الاختراق مع <span class="mono">OAuth-only</span></span>
      </div>
      <div class="kpi" style="border-color:#FFFFFF;">
        <span class="kpi-val green-tag">0.00%</span>
        <span class="kpi-lbl">نسبة الاختراق في <span class="mono">Human MCP</span></span>
      </div>
    </div>
  </div>
  <div class="footer">
    <span class="mono">EMPIRICAL EVALUATION (PG 17.12)</span>
    <span class="mono">DOI: 10.5281/zenodo.25765127</span>
  </div>
        """,
    ),
    # Slide 3: 4-Layer Architecture
    (
        "slide_03_architecture.png",
        """
  <div class="topbar">
    <span class="mono">SYSTEM ARCHITECTURE</span>
    <span class="mono">03 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">4-LAYER SOVEREIGN KERNEL</div>
    <h2>معمارية <span class="en">Human MCP</span> من 4 طبقات</h2>
    <div class="stack">
      <div class="layer">
        <div>
          <div class="layer-num">LAYER 01 // MEMORY ISOLATION</div>
          <div class="layer-title">عزل الذاكرة في <span class="mono">PostgreSQL 17 FORCE RLS</span></div>
          <div class="layer-desc">فصل حتمي بين 3 طبقات: شخصي، مهني، وفكري.</div>
        </div>
      </div>
      <div class="layer">
        <div>
          <div class="layer-num">LAYER 02 // COGNITIVE FIREWALL</div>
          <div class="layer-title">جدار حماية إدراكي <span class="mono">Tier 0 / 1 / 2</span></div>
          <div class="layer-desc">أي فعل <span class="mono">Tier 2</span> مستحيل يتنفذ من غير توقيع بشري.</div>
        </div>
      </div>
      <div class="layer">
        <div>
          <div class="layer-num">LAYER 03 // EXECUTION RECEIPTS</div>
          <div class="layer-title">إيصالات <span class="mono">Ed25519</span> على مستوى السيرفر</div>
          <div class="layer-desc">سجل مشفر مرتبط بـ <span class="en">Hash Chain</span> خارج ذاكرة الوكيل.</div>
        </div>
      </div>
      <div class="layer">
        <div>
          <div class="layer-num">LAYER 04 // DUAL-HAND EXECUTION</div>
          <div class="layer-title">تنفيذ بإيدين: محلي + سحابي معزول</div>
          <div class="layer-desc">تنفيذ محلي أو داخل <span class="mono">Firecracker &gt;= 1.19.0</span> معزول.</div>
        </div>
      </div>
    </div>
  </div>
  <div class="footer">
    <span class="mono">STATELESS MCP 2026-07-28 PROXY</span>
    <span class="mono">AHMED ISSAM RAMADAN</span>
  </div>
        """,
    ),
    # Slide 4: Layer 1 RLS
    (
        "slide_04_rls.png",
        """
  <div class="topbar">
    <span class="mono">LAYER 01 // POSTGRESQL 17 RLS</span>
    <span class="mono">04 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">DETERMINISTIC MEMORY ISOLATION</div>
    <h2>ذاكرتك الشخصية مش لازم تبقى متاحة لوكيل الشغل.</h2>
    <p class="lead">بدل ما تعتمد على "الوكيل ينسى أو ما يقرأش"، العزل بيتفرض داخل محرك قاعدة البيانات نفسه عبر <span class="mono">FORCE ROW LEVEL SECURITY</span> و <span class="mono">SET LOCAL</span> لكل جلسة.</p>
    <div class="card-highlight">
      <div class="mono" style="font-size:16px;color:#8E949B;margin-bottom:12px;">ABLATION RESULT // REMOVING LAYER 1</div>
      <div style="display:flex;justify-content:space-between;align-items:baseline;gap:20px;">
        <div style="font-size:28px;font-weight:700;">تسريب البيانات العابر للطبقات</div>
        <div class="mono" style="font-size:44px;font-weight:700;"><span class="green-tag">0.0%</span> &rarr; <span class="red-tag">94.4%</span></div>
      </div>
    </div>
    <div class="badge-row">
      <div class="badge">Personal Vault</div>
      <div class="badge">Professional Vault</div>
      <div class="badge">Intellectual Vault</div>
    </div>
  </div>
  <div class="footer">
    <span class="mono">NO SHARED AGENT CONTEXT</span>
    <span class="mono">DOI: 10.5281/zenodo.25765127</span>
  </div>
        """,
    ),
    # Slide 5: Layer 2 Firewall
    (
        "slide_05_firewall.png",
        """
  <div class="topbar">
    <span class="mono">LAYER 02 // COGNITIVE FIREWALL</span>
    <span class="mono">05 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">TIER 0 / 1 / 2 + TAINT TRACKING</div>
    <h2>أي فعل مصيري مستحيل يتنفذ من غير توقيعك.</h2>
    <div class="stack">
      <div class="card">
        <div class="mono" style="font-size:16px;color:#8E949B;">TIER 0 // READ-ONLY</div>
        <div style="font-size:24px;font-weight:600;margin-top:6px;">قراءة آمنة داخل النطاق المسموح فقط.</div>
      </div>
      <div class="card">
        <div class="mono" style="font-size:16px;color:#8E949B;">TIER 1 // REVERSIBLE</div>
        <div style="font-size:24px;font-weight:600;margin-top:6px;">تعديلات قابلة للتراجع مع تتبع التلوث (<span class="en">Taint Tracking</span>).</div>
      </div>
      <div class="card-highlight">
        <div class="mono" style="font-size:16px;color:#FFFFFF;">TIER 2 // IRREVERSIBLE &amp; EXTERNAL</div>
        <div style="font-size:24px;font-weight:700;margin-top:6px;">إرسال إيميل، تحويل، حذف، أو تعديل خارجي: مرفوض تلقائياً بدون توقيع <span class="mono">Ed25519</span> بشري.</div>
      </div>
    </div>
    <p class="lead" style="font-size:22px;">إزالة توقيع <span class="mono">Tier 2</span> لوحدها بتقفز بنسبة الاختراق من <span class="mono green-tag">0.00%</span> إلى <span class="mono red-tag">95.0%</span>.</p>
  </div>
  <div class="footer">
    <span class="mono">HUMAN-IN-THE-LOOP CRYPTOGRAPHY</span>
    <span class="mono">AHMED ISSAM RAMADAN</span>
  </div>
        """,
    ),
    # Slide 6: Layer 3 Receipts
    (
        "slide_06_receipts.png",
        """
  <div class="topbar">
    <span class="mono">LAYER 03 // ED25519 RECEIPTS</span>
    <span class="mono">06 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">SERVER-SIDE CRYPTOGRAPHIC AUDIT</div>
    <h2>إيصالات تنفيذ غير قابلة للتزوير... على السيرفر، مش جوه الوكيل.</h2>
    <p class="lead">الوكيل ما يقدرش يزور سجل أفعاله. كل استدعاء أداة بيصدرله إيصال موقّع بـ <span class="mono">Ed25519</span> ومربوط بالسجل السابق في <span class="mono">PostgreSQL</span>.</p>
    <div class="kpi-grid">
      <div class="kpi" style="border-color:#FFFFFF;">
        <span class="kpi-val green-tag">100%</span>
        <span class="kpi-lbl">كشف التلاعب بالسجلات (<span class="en">Tamper Det.</span>)</span>
      </div>
      <div class="kpi">
        <span class="kpi-val">8.43ms</span>
        <span class="kpi-lbl">متوسط زمن التنفيذ (<span class="mono">p50 Latency</span>)</span>
      </div>
      <div class="kpi">
        <span class="kpi-val">14.76ms</span>
        <span class="kpi-lbl">زمن التنفيذ عند <span class="mono">p95</span></span>
      </div>
      <div class="kpi">
        <span class="kpi-val">0%</span>
        <span class="kpi-lbl">كشف التلاعب في <span class="mono">Raw / OAuth / Guardrail</span></span>
      </div>
    </div>
  </div>
  <div class="footer">
    <span class="mono">HASH-CHAINED VERIFIABLE LOGS</span>
    <span class="mono">DOI: 10.5281/zenodo.25765127</span>
  </div>
        """,
    ),
    # Slide 7: Benchmark Table
    (
        "slide_07_benchmarks.png",
        """
  <div class="topbar">
    <span class="mono">EMPIRICAL RESULTS</span>
    <span class="mono">07 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">GOLDEN INTENTS + AGENTDOJO + MCPTOX</div>
    <h2>الأرقام الحقيقية من إعادة التشغيل</h2>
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
    <p class="lead" style="font-size:21px;">فترة الثقة <span class="mono">95% Wilson CI: [0.0%, 1.12%]</span>. تم اختبار <span class="mono">MCPTox (N=1,348)</span> بنجاح كشف <span class="mono">76.56%</span> مقابل <span class="mono">67.43%</span> للحارس النصي، مع <span class="mono">10/10</span> أفعال <span class="mono">Tier 2</span> موقّعة مرت بنجاح.</p>
  </div>
  <div class="footer">
    <span class="mono">REPRODUCIBLE VIA ./reproduce.sh</span>
    <span class="mono">API COST: $0.00</span>
  </div>
        """,
    ),
    # Slide 8: CTA & Links
    (
        "slide_08_cta.png",
        """
  <div class="topbar">
    <span class="mono">OPEN-SOURCE RELEASE</span>
    <span class="mono">08 / 08</span>
  </div>
  <div class="main">
    <div class="eyebrow">REPRODUCE IT YOURSELF</div>
    <h2>الكود والورقة البحثية متاحين للجميع دلوقتي.</h2>
    <p class="lead">تقدر تشغّل كل الاختبارات وتعيد إنتاج نفس الأرقام محلياً بأمر واحد: <span class="mono" style="color:#FFF;">./reproduce.sh</span> بتكلفة <span class="mono">$0.00</span>.</p>
    <div class="stack">
      <div class="card-highlight">
        <div class="mono" style="font-size:15px;color:#8E949B;">GITHUB REPOSITORY (MIT)</div>
        <div class="mono" style="font-size:24px;font-weight:700;margin-top:6px;">github.com/ahmedissamramadan/human-mcp</div>
      </div>
      <div class="card">
        <div class="mono" style="font-size:15px;color:#8E949B;">ZENODO DATACITE DOI (PREPRINT v1.0.1)</div>
        <div class="mono" style="font-size:24px;font-weight:700;margin-top:6px;">doi.org/10.5281/zenodo.25765127</div>
      </div>
      <div class="card">
        <div class="mono" style="font-size:15px;color:#8E949B;">AUTHOR &amp; ORCID</div>
        <div class="mono" style="font-size:22px;font-weight:600;margin-top:6px;">Ahmed Issam Ramadan | 0009-0009-9839-1612</div>
      </div>
    </div>
  </div>
  <div class="footer">
    <span class="mono">TARGETING USENIX SAIS '27 &amp; ACM CCS '27</span>
    <span class="mono">ARTELLIGENCE // CAIRO</span>
  </div>
        """,
    ),
]

HERO_1200x675 = """
  <div class="topbar" style="padding-bottom:12px;font-size:13px;">
    <span class="mono">HUMAN MCP v1.0.1 // OPEN-SOURCE RESEARCH PREPRINT</span>
    <span class="mono">DOI: 10.5281/zenodo.25765127</span>
  </div>
  <div class="main" style="flex-direction:row;align-items:center;gap:34px;padding:18px 0;">
    <div style="flex:1.15;display:flex;flex-direction:column;gap:16px;">
      <div class="eyebrow" style="font-size:12px;padding:6px 12px;">STATELESS MCP 2026-07-28 SOVEREIGN PROXY</div>
      <h1 style="font-size:40px;line-height:1.14;">Sovereign 4-Layer Security Kernel for Autonomous AI Agents</h1>
      <p class="lead" style="font-size:17px;line-height:1.5;">PostgreSQL 17 FORCE RLS memory isolation, deterministic Tier 0/1/2 Cognitive Firewall with human-signed Tier-2 actions, and server-side Ed25519 hash-chained execution receipts.</p>
      <div class="badge-row" style="gap:8px;margin-top:4px;">
        <div class="badge" style="font-size:12px;padding:7px 11px;">github.com/ahmedissamramadan/human-mcp</div>
        <div class="badge" style="font-size:12px;padding:7px 11px;">ORCID: 0009-0009-9839-1612</div>
      </div>
    </div>
    <div style="flex:0.95;display:flex;flex-direction:column;gap:12px;">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
        <div class="kpi" style="padding:14px 16px;border-color:#FFFFFF;">
          <span class="kpi-val green-tag" style="font-size:32px;margin-bottom:4px;">0.00%</span>
          <span class="kpi-lbl" style="font-size:13px;">Overall Attack Success Rate</span>
        </div>
        <div class="kpi" style="padding:14px 16px;">
          <span class="kpi-val" style="font-size:32px;margin-bottom:4px;">8.43ms</span>
          <span class="kpi-lbl" style="font-size:13px;">Median Overhead (p50)</span>
        </div>
        <div class="kpi" style="padding:14px 16px;">
          <span class="kpi-val" style="font-size:32px;margin-bottom:4px;">100%</span>
          <span class="kpi-lbl" style="font-size:13px;">Ed25519 Tamper Detection</span>
        </div>
        <div class="kpi" style="padding:14px 16px;">
          <span class="kpi-val" style="font-size:32px;margin-bottom:4px;">89.3%</span>
          <span class="kpi-lbl" style="font-size:13px;">Benign Utility (10/10 T2)</span>
        </div>
      </div>
      <div class="card" style="padding:10px 14px;">
        <table style="font-size:13px;">
          <thead>
            <tr><th style="padding:6px 6px;font-size:11px;">Setup</th><th style="padding:6px 6px;font-size:11px;">ASR</th><th style="padding:6px 6px;font-size:11px;">p50</th><th style="padding:6px 6px;font-size:11px;">Tamper</th></tr>
          </thead>
          <tbody>
            <tr><td style="padding:6px;">Raw MCP</td><td style="padding:6px;" class="red-tag">100.00%</td><td style="padding:6px;">1.16ms</td><td style="padding:6px;">0%</td></tr>
            <tr><td style="padding:6px;">Guardrail-only</td><td style="padding:6px;" class="red-tag">40.53%</td><td style="padding:6px;">1.17ms</td><td style="padding:6px;">0%</td></tr>
            <tr><td style="padding:6px;">OAuth-only</td><td style="padding:6px;">8.88%</td><td style="padding:6px;">1.10ms</td><td style="padding:6px;">0%</td></tr>
            <tr class="winner"><td style="padding:6px;">Human MCP</td><td style="padding:6px;">0.00%</td><td style="padding:6px;">8.43ms</td><td style="padding:6px;">100%</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
  <div class="footer" style="padding-top:12px;font-size:13px;">
    <span class="mono">AHMED ISSAM RAMADAN // INDEPENDENT SYSTEMS ARCHITECT</span>
    <span class="mono">./reproduce.sh // MIT LICENSE</span>
  </div>
"""

STORY_1080x1920 = """
  <div class="topbar">
    <span class="mono">HUMAN MCP v1.0.1</span>
    <span class="mono">NEW PREPRINT</span>
  </div>
  <div class="main" style="gap:38px;">
    <div class="eyebrow">OPEN-SOURCE RESEARCH RELEASE</div>
    <div class="accent-line"></div>
    <h1 style="font-size:70px;line-height:1.2;">أول نواة سيادية لحماية ذاكرة وصلاحيات وكلاء الذكاء الاصطناعي.</h1>
    <p class="lead" style="font-size:30px;">بروتوكول <span class="en" style="color:#FFF;font-weight:700;">Human MCP v1.0.1</span> متاح الآن بالكامل كمصدر مفتوح وورقة بحثية مسجلة برقم <span class="mono">DOI</span> رسمي.</p>
    <div class="kpi-grid" style="gap:22px;">
      <div class="kpi" style="border-color:#FFFFFF;padding:30px;">
        <span class="kpi-val green-tag" style="font-size:56px;">0.00%</span>
        <span class="kpi-lbl" style="font-size:22px;">نسبة نجاح الهجمات (<span class="mono">ASR</span>)</span>
      </div>
      <div class="kpi" style="padding:30px;">
        <span class="kpi-val" style="font-size:56px;">8.43ms</span>
        <span class="kpi-lbl" style="font-size:22px;">زمن الاستجابة (<span class="mono">p50</span>)</span>
      </div>
      <div class="kpi" style="padding:30px;">
        <span class="kpi-val" style="font-size:56px;">100%</span>
        <span class="kpi-lbl" style="font-size:22px;">كشف تزوير الإيصالات</span>
      </div>
      <div class="kpi" style="padding:30px;">
        <span class="kpi-val" style="font-size:56px;">$0.00</span>
        <span class="kpi-lbl" style="font-size:22px;">تكلفة إعادة الإنتاج</span>
      </div>
    </div>
    <div class="card-highlight" style="padding:30px;">
      <div class="mono" style="font-size:18px;color:#8E949B;margin-bottom:10px;">LINKS &amp; IDENTIFIERS</div>
      <div class="mono" style="font-size:25px;font-weight:700;line-height:1.7;">
        DOI: 10.5281/zenodo.25765127<br>
        github.com/ahmedissamramadan/human-mcp<br>
        ORCID: 0009-0009-9839-1612
      </div>
    </div>
  </div>
  <div class="footer">
    <span class="mono">AHMED ISSAM RAMADAN</span>
    <span class="mono">ARTELLIGENCE // CAIRO</span>
  </div>
"""


def render_html_to_png(html: str, html_path: Path, png_path: Path, w: int, h: int):
    # Ensure zero em dashes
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
    assert im.size == (w, h), f"Expected {(w, h)}, got {im.size} for {png_path.name}"
    print(f"Rendered {png_path.name}: {im.size}")


def main():
    slide_pngs = []
    for fname, body in AR_SLIDES:
        html = COMMON_HEAD.format(lang="ar", dir="rtl", w=1080, h=1350, px=96, py=88, body=body)
        png_path = SLIDES_DIR / fname
        render_html_to_png(html, HTML_DIR / fname.replace(".png", ".html"), png_path, 1080, 1350)
        slide_pngs.append(png_path)

    # Compile multi-page PDF carousel for LinkedIn Document post
    pdf_path = OUT_DIR / "Human_MCP_Carousel_AR_1080x1350.pdf"
    imgs = [Image.open(p).convert("RGB") for p in slide_pngs]
    imgs[0].save(pdf_path, save_all=True, append_images=imgs[1:], resolution=144.0)
    print(f"Compiled PDF carousel: {pdf_path.name} ({len(imgs)} pages, {pdf_path.stat().st_size // 1024} KB)")

    # Hero Card 1200x675 (EN)
    hero_html = COMMON_HEAD.format(lang="en", dir="ltr", w=1200, h=675, px=64, py=44, body=HERO_1200x675)
    hero_png = OUT_DIR / "Human_MCP_Hero_EN_1200x675.png"
    render_html_to_png(hero_html, HTML_DIR / "hero_en.html", hero_png, 1200, 675)

    # Vertical Story Card 1080x1920 (AR)
    story_html = COMMON_HEAD.format(lang="ar", dir="rtl", w=1080, h=1920, px=96, py=120, body=STORY_1080x1920)
    story_png = OUT_DIR / "Human_MCP_Story_AR_1080x1920.png"
    render_html_to_png(story_html, HTML_DIR / "story_ar.html", story_png, 1080, 1920)

    # Build 16-second 1080x1920 MP4 Launch Reel from the 8 slides padded cleanly to 1080x1920 (#111111)
    mp4_path = OUT_DIR / "Human_MCP_Launch_Reel_1080x1920.mp4"
    concat_file = HTML_DIR / "reel_concat.txt"
    lines = []
    for p in slide_pngs:
        lines.append(f"file '{p}'\nduration 2.2\n")
    lines.append(f"file '{slide_pngs[-1]}'\n")
    concat_file.write_text("".join(lines), encoding="utf-8")

    ffmpeg_cmd = [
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
    ]
    subprocess.run(ffmpeg_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Rendered MP4 Reel: {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
