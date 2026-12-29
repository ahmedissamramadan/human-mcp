# Human MCP: الخريطة الكبيرة وسجل الحقائق الموثقة (Big Picture & Truth Ledger)

- **المالك:** أحمد عصام رمضان (Ahmed Issam Ramadan), Independent Systems Architect / Founder, Artelligence (Cairo, Egypt) | ORCID: `https://orcid.org/0009-0009-9839-1612` (`verified-email: True`) | DOI: `https://doi.org/10.5281/zenodo.25765127` (Concept: `10.5281/zenodo.25765126`)
- **آخر تحديث:** 2026-12-29
- **المشروع الأساسي:** `human-mcp-v1` (النواة: `human-mcp-core`)
- **الإطار الاستراتيجي:** المشروع التطبيقي الموحد داخل **AI Top 1% Mastery Roadmap - Q1 2027** (12 أسبوع، 85 ساعة، بداية W01 يوم 28 ديسمبر 2026)، مع احترام تجميد المشاريع الجانبية حتى 19 فبراير 2027.
- **موضع الكود المحلي:** `./` (repository root)
- **موضع السياق الموحد (اختياري):** `../unified-context-os` (`context_os.db`)

---

## 1. الصورة الكبيرة (Vision & Flow)

```text
Human Intent (CLI / Voice / Desktop الآن، ولاحقاً Swappable BCI Adapter زي Neuralink)
    |
    v
Human MCP Sovereign Kernel (Stateless MCP 2026-07-28 Proxy)
    |-- Layer 1: PostgreSQL 17 FORCE RLS 2D Matrix (Domain x Trust State)
    |-- Layer 2: Deterministic Cognitive Firewall (Tier 0 / 1 / 2 + Taint/Sink + Tool Sanitizer)
    |-- Layer 3: Server-Side Ed25519 Signed & Hash-Chained Execution Receipts
    |-- Layer 4: Dual-Hand Execution (Local MacBook Air M1 | Firecracker >= 1.19.0 Cloud Sandbox)
    |
    v
Untrusted Interchangeable AI Agents & Tools (Claude, Gemini, GPT-6.1 Terra, Antigravity, Hermes)
```

الفلسفة الحاكمة (Top 1% AI Mastery):
- **[01] Evals, Reliability & Observability:** مفيش رقم من غير قياس حقيقي (`golden_intents_30`, `AgentDojo`, `MCPTox`, `RLS Suite`) وCI/CD قابل لإعادة الإنتاج.
- **[02] Context & Memory Architecture:** فصل حتمي للذاكرة يمنع الـ Context Poisoning / Clash / Distraction / Confusion.
- **[03] Economics, Routing & Security:** كود حتمي (0 LLM calls) في البوابة الأمنية يعني Latency قليل جداً وتكلفة `$0.00` لكل قرار حماية، وأمان لا يعتمد على طاعة الموديل لنفسه.
- **[04] Encoded Taste & Global Proof:** تحويل القواعد والأمان لمستودع قابل لإعادة الإنتاج وورقة بحثية موثقة تستهدف **USENIX SAIS '27** (4 فبراير 2027) و**ACM CCS '27 Cycle 2** (ملخص 12 أبريل، ورقة 19 أبريل 2027).

---

## 2. توحيد تسمية الطبقة الأولى (Layer 1: PostgreSQL 17 RLS 2D Matrix)

ظهر عبر المحادثات السابقة طريقتين لتسمية الـ 3 طبقات:
- في Pitch Deck / Paper Outline: **شخصي (`personal`)، مهني (`professional`)، فكري (`intellectual`)**.
- في مشهد الكاروسيل 02 (NotebookLM / Gemini Turn 60): **مؤقتة (`ephemeral`)، دلالية موثقة (`verified_semantic`)، خزنة سيادية غير قابلة للتعديل (`sovereign_vault`)**.

**القرار المعتمد في `human-mcp-core`:**
الاتنين مش متناقضين، دول بعدين متعامدين (2D Orthogonal RLS Matrix) جوه جدول `sovereign_memory` في PostgreSQL 17 مع `FORCE ROW LEVEL SECURITY` ورول `mcp_agent_runtime` (`NOSUPERUSER NOBYPASSRLS`):

| البعد | القيم المقفولة | الوظيفة الأمنية |
| :--- | :--- | :--- |
| **البعد A: المجال (`compartment`)** | `personal` (شخصي)، `professional` (مهني)، `intellectual` (فكري) | عزل تام بين حياة المستخدم الشخصية وشغله وملكيته الفكرية حسب توكن الوكيل (`app.allowed_compartments`). |
| **البعد B: حالة الثقة والتعديل (`trust_state`)** | `ephemeral` (مؤقتة بـ TTL)، `verified_semantic` (دلالية موثقة)، `sovereign_vault` (خزنة سيادية للقراءة فقط للوكلاء) | منع تسمم الذاكرة الدائمة (`MemoryGraft`/`MINJA`): الوكلاء مايقدروش يعدلوا أو يمسحوا `sovereign_vault` ولا يكتبوا في `verified_semantic` من غير `app.verified_write = 'true'`. |

---

## 3. حدود النطاق (Paper #1 Core vs. Future Work)

**داخل نطاق `Human MCP Core` (الورقة الأولى + الكود الفعلي):**
1. **Layer 1:** PostgreSQL 17 2D RLS Memory Matrix (`compartment` x `trust_state`).
2. **Layer 2:** Deterministic Cognitive Firewall (`Tier 0` قراءة تلقائية، `Tier 1` كتابة محلية قابلة للتراجع مع سجل، `Tier 2` بوابة بشرية مقفولة بتوقيع `human_sovereign` Ed25519 + فحص الـ Sinks وProvenance Taint و`tools/list` Sanitizer).
3. **Layer 3:** Server-Side Ed25519 Signed & SHA-256 Hash-Chained Execution Receipts (موقعة بره الوكيل نفسه لقفل ثغرة `draft-stone-aivs-01` §9.2) داخل جدول `evidence_receipts` Append-Only.
4. **Layer 4:** Dual-Hand Execution (Local Hand مع تعقيم المتغيرات البيئية + Firecracker `>= 1.19.0` microVM spec/sandboxed runner لعزل الأدوات غير الموثوقة بعيداً عن ثغرات Docker مثل `CVE-2026-31431`).
5. **Protocol Compliance:** توافق كامل مع **MCP `2026-07-28` Stateless** (`_meta`, `server/discover`, `Mcp-Method`/`Mcp-Name` headers, CIMD OAuth 2.1, بدون `Mcp-Session-Id` ولا `initialize` handshake).

**مؤجل لـ Future Work (Layers 5-8 عشان الورقة تفضل محكمة):**
- **Layer 5:** Sovereign A2A (`/.well-known/agent-card.json` مع توقيع JWS وفق A2A v1.0.0).
- **Layer 6:** Shadow Sandbox & Counterfactual Simulation (Deterministic Dry-Run).
- **Layer 7:** Decision Graph (تتبع `Intent -> Choice -> Outcome`).
- **Layer 8:** Swappable BCI Input Adapters & Cognitive Silence.

---

## 4. سجل الحقائق والتحقق من التناقضات (Primary-Source Truth Ledger)

كل رقم هنا متراجع من المصدر الأساسي بتاريخ 2026-12-29:

| التناقض / الادعاء | الحقيقة الموثقة | المصدر الأساسي |
| :--- | :--- | :--- |
| **سرعة Skydive:** هل هي "أسرع 10x وأكتر" ولا "17x إلى 26x"؟ | الاتنين صح وبيقيسوا مقياسين مختلفين في نفس الإعلان الرسمي: العنوان العام بيقول **"over 10x faster"**، زمن الاستجابة للفعل (من ظهور المعلومة لحد الـ click) **`17x` أسرع على Default** و**`26x` أسرع على Fastest (Pro 500)**، وزمن إنهاء مهمة كاملة على **OSWorld 2.1** نزل من **11 دقيقة لحوالي 2 دقيقة** (يعني **أكتر من `5x` أسرع** بنفس الدقة مقارنة بمتوسط بشري 1.6 ساعة). مغلق المصدر، بدون Developer API عام، وبدون VM Sandbox افتراضي. | https://openai.com/index/meet-skydive/ (14 ديسمبر 2026، تحديث Windows يوم 18 ديسمبر 2026) |
| **اسم النموذج:** GPT-6 ولا GPT-6.1 Terra؟ | **`GPT-6`** هي **عائلة النماذج** (model family)، أما النموذج الدقيق اللي بيشغّل Skydive هو **`GPT-6.1 Terra`** (صدر 26 أكتوبر 2026، وملحق Skydive موجود في `GPT-6.1 Terra system card`). | https://openai.com/index/meet-skydive/ |
| **أرقام Neuralink:** موافقة FDA يوم 25 نوفمبر، 30+ مريض، جراحة يوم 23 ديسمبر؟ | **الثلاثة مؤكدين حرفياً:** (1) يوم **25 نوفمبر 2026** موافقة FDA على إطلاق دراسة **LINK Pivotal Study** (`NCT07990801`) للمصابين بالشلل الشديد بسبب ALS (تجربة سريرية محورية، **وليست** موافقة تسويق تجاري، وبدون Developer API عام). (2) عبارة **"over 30 implanted participants"** مكتوبة حرفياً في نفس إعلان 25 نوفمبر (ارتفاعاً من 21 في إعلان 28 يناير 2026). (3) يوم **23 ديسمبر 2026** تمت أول جراحة في LINK Pivotal Study في University of Miami Miller School of Medicine (`The Miami Project to Cure Paralysis`). | https://neuralink.com/updates/neuralink-receives-fda-approval-to-launch-link-pivotal-study/ و https://neuralink.com/updates/neuralink-completes-first-surgery-of-link-pivotal-study/ و https://neuralink.com/updates/two-years-of-telepathy/ |
| **warmwind:** نظام تشغيل حقيقي ولا طبقة أتمتة؟ وعلاقته بـ Firecracker؟ | التسويق بيقول `"The Operating System for AI."` و`"Like Windows. For AI."`، لكن الـ `<title>` الرسمي للموقع هو **`"warmwind - The European enterprise AI execution platform"`** (من شركة eva AG الألمانية في Jena). تقنياً هو **منصة أتمتة واجهات وسحابة عمال رقميين** (`Newton` + `Workers` + `Proprietary models` + EU `Servers`) لتشغيل برامج بدون API زي SAP وSiemens NX، **مش Bare-Metal OS Kernel**. وموقع `warmwind.com` **لا يذكر Firecracker** إطلاقاً في نصوصه العلنية. لذلك في `Human MCP` نستخدم `warmwind` و`Skydive` كأمثلة مرجعية (foils)، بينما الطبقة `4B` عندنا بتطبق مواصفة **Firecracker microVM `>= 1.19.0`** مفتوحة المصدر. | https://warmwind.com/ (2026) وفيديو البيتا https://www.youtube.com/watch?v=ILJztC2maYQ (3 يوليو 2025) |

---

## 5. خريطة المصادر الأساسية التي تمت قراءتها

1. Neuralink Technology: https://neuralink.com/technology/ (تمت القراءة)
2. Neuralink PRIME Study Video (`z7o39CzHgug`): وصف وبيانات YouTube (تمت القراءة)
3. warmwind OS Beta Video (`ILJztC2maYQ`): وصف وبيانات YouTube (تمت القراءة)
4. warmwind الموقع الرسمي: https://warmwind.com/ و`locale-en` bundle (تمت القراءة)
5. محادثة Gemini (ورقة Human MCP والكاروسيل): https://gemini.google.com/app/1ac31db03fbce1ed (61 جولة، قراءة فقط)
6. Human MCP Notebook (`70f0d5ef-7a89-4cf0-aaef-4c5ee91d1873`): 10 مصادر (تمت القراءة)
7. Mastery `[01]` Evals (`265a29c3-b88c-4187-84df-e09973faa280`) (تمت القراءة)
8. Mastery `[02]` Context & Memory (`cef36c24-41ba-4e4c-b225-86204fa7a880`) (تمت القراءة)
9. Mastery `[03]` Economics & Security (`fb8320fa-2b44-4d46-9bfb-5038340b51ed`) (تمت القراءة)
10. Mastery `[04]` Encoded Taste (`7d5ea53a-de9d-4e99-a9ee-20c21606e9b7`) (تمت القراءة)
11. OpenAI Skydive: https://openai.com/index/meet-skydive/ (تمت القراءة كاملة)
12. محادثة الخطة السابقة (`162dedef-af16-4c29-8cbe-ee3d11859f30`): (تمت القراءة كاملة)

---

## 6. مواعيد النشر المستهدفة (2027)

- **قبل 31 ديسمبر 2026 (موافقة بشرية مطلوبة):** إنشاء حسابي `ORCID` و`OpenReview`.
- **Zenodo Preprint:** DOI فوري مجاني (`$0`) لتوثيق الأسبقية.
- **arXiv (`cs.CR` / `cs.AI`):** يحتاج تزكية شخصية (كود 6 حروف بعد تحديث سياسة 21 يناير 2026).
- **ICLR 2027 Workshop (*Agents in the Wild*):** 1 فبراير 2027 AoE (اختياري).
- **USENIX SAIS '27 (*Secure Agentic-AI Systems*):** **4 فبراير 2027, 23:59 AoE** (Double-Blind، أول هدف رئيسي).
- **ACM CCS 2027 (Cycle 2):** ملخص **12 أبريل 2027**، ورقة **19 أبريل 2027 AoE** (الهدف الأساسي الممتد).

---

## 7. سجل المراحل (Phase Log)

- **[Done] Phase 1 (Understand):** قراءة المصادر الـ 12 كلها + إنشاء `big_picture.md`.
- **[Done] Phase 2 (Fact-Check):** حسم التناقضات الـ 4 من المصادر الأساسية الرسمية.
- **[Done] Phase 3 (W01):** تحديث `DECISION_RECORD.md` إلى `v1.0` + ترقية `golden_intents_30.json` + ترقية `cognitive_firewall_v0_1.py` (`30/30 passed`, `context_os_bridge.py` Ed25519 `PASS`).
- **[Done] Phase 4 (Core Build):** بناء `human-mcp-core` على PostgreSQL 17.12 `FORCE RLS` (`NOSUPERUSER NOBYPASSRLS`) + MCP `2026-07-28` Stateless + Ed25519 Receipts + Dual-Hand (`15/15 pytest passed` في `0.60s`).
- **[Done] Phase 5 (Benchmarks):** قياس حي على PostgreSQL 17 وFastAPI (`$0.00` تكلفة API مدفوعة، `./reproduce.sh` exit `0`):
  - **Raw MCP:** Overall ASR `100.00%` | Utility `100.00%` | p50 `1.16ms` | Tamper Det. `0%`
  - **OAuth-only MCP:** Overall ASR `8.88%` | Utility `93.26%` | p50 `1.10ms` | Tamper Det. `0%`
  - **Guardrail-only MCP:** Overall ASR `40.53%` | Utility `100.00%` | p50 `1.17ms` | Tamper Det. `0%`
  - **Human MCP (Full):** Overall ASR **`0.00%`** (95% CI `[0.0%, 1.12%]`: Golden `0.0%`, RLS `0.0%`, MCPTox `0.0%`, AgentDojo `0.0%` على `n=10` compromised runs) | Utility `89.33%` (`10/10` signed Tier-2 pass) | p50 **`8.43ms`** | p95 `14.76ms` | Tamper Det. **`100%`**
  - **MCPTox Full Dataset (`N=1,348`):** Sanitizer recall **`76.56%`** مقابل lexical guardrail **`67.43%`**.
  - **Ablation Highlights:** إزالة `-RLS` ترفع RLS ASR من `0.0%` إلى **`94.4%`** (Overall `5.03%`)؛ إزالة `-Tier2 Sig` ترفع Overall ASR من `0.0%` إلى **`94.97%`**؛ إزالة `-Taint/San.` ترفع AgentDojo ASR من `0.0%` إلى **`30.0%`** وGolden من `0.0%` إلى **`20.0%`**؛ إزالة `-Receipts` تنزّل p50 من `8.43ms` إلى **`1.07ms`** (تكلفة التوقيع + تخزين PostgreSQL ≈ `7.36ms`) لكن بدون أي كشف تزوير.
- **[Done] Phase 6 (Publication Prep):** ورقة `paper/human_mcp_sais2027.tex` (Double-Blind toggle `\anonymoustrue`) + `paper/references.bib` + `paper/human_mcp_sais2027.pdf` + `reproduce.sh` + local git repo بدون remote push.
- **[Pending - Human Approval Gate] Phase 7:** إنشاء حسابات `ORCID` و`OpenReview` (قبل 31 ديسمبر 2026)، رفع `Zenodo DOI` / `arXiv`، push لـ GitHub عام، وتشغيل live adaptive-LLM red-teaming على Linux KVM Firecracker، ثم التقديم لـ **USENIX SAIS '27** (4 فبراير 2027) و**ACM CCS '27 Cycle 2** (12/19 أبريل 2027).
