# Human MCP v1.0.1 - Multi-Platform Distribution Copy Pack

All numbers verified via `./reproduce.sh` (PostgreSQL 17.12, `$0.00` API cost). Zero em dashes (`U+2014`).
- **Preprint DOI (Zenodo v1.0.1):** https://doi.org/10.5281/zenodo.25765127
- **GitHub Repo (MIT):** https://github.com/ahmedissamramadan/human-mcp
- **ORCID:** https://orcid.org/0009-0009-9839-1612

---

## 1. LinkedIn (Egyptian Arabic Flagship Carousel Post - PUBLISHED LIVE)
Attach: `Human_MCP_Carousel_AR_1080x1350.pdf` (8 slides)

وكلاء الذكاء الاصطناعي النهاردة بقت أسرع 17 إلى 26 مرة في تنفيذ الأوامر... بس المشكلة الحقيقية مش في السرعة ولا في ذكاء النموذج. المشكلة في الصلاحيات المفتوحة.

لما بتدي وكيل صلاحية مباشرة على بروتوكول MCP الخام، أي Prompt Injection أو أداة مسمومة تقدر تسحب ذاكرتك الشخصية وتنفذ أفعال مصيرية باسمك من غير ما تحس.

عشان كده النهاردة بنشر Human MCP v1.0.1 كمصدر مفتوح وورقة بحثية مسجلة برقم DOI رسمي (Preprint).

المعمارية مبنية على 4 طبقات حتمية فوق MCP 2026-07-28:
1. عزل الذاكرة داخل PostgreSQL 17 FORCE RLS (شخصي، مهني، فكري).
2. جدار حماية إدراكي Tier 0/1/2: أي فعل مصيري (Tier 2) مستحيل يتنفذ من غير توقيع بشري مشفر.
3. إيصالات تنفيذ Ed25519 على مستوى السيرفر ومربوطة بـ Hash Chain خارج ذاكرة الوكيل.
4. تنفيذ بإيدين: محلي + سحابي معزول على Firecracker >= 1.19.0.

الأرقام الحقيقية من إعادة التشغيل (Golden Intents + AgentDojo + MCPTox):
- Raw MCP: نسبة نجاح الهجمات 100.00%
- Guardrail-only: نسبة الاختراق 40.53%
- OAuth-only: نسبة الاختراق 8.88%
- Human MCP (Full): نسبة الاختراق 0.00% (95% Wilson CI: [0.0%, 1.12%])
- متوسط زمن الاستجابة: 8.43ms (p95: 14.76ms)
- كشف التلاعب بالسجلات: 100% (مقابل 0% في باقي الإعدادات)
- Utility على الطلبات السليمة: 89.3% (10/10 أفعال Tier 2 موقّعة مرت بنجاح)

الكود بالكامل مفتوح المصدر (MIT)، وتقدر تعيد إنتاج كل الأرقام دي محلياً بأمر واحد `./reproduce.sh` بتكلفة $0.00.

الورقة البحثية (Zenodo DOI):
https://doi.org/10.5281/zenodo.25765127

الكود وإعادة الإنتاج (GitHub):
https://github.com/ahmedissamramadan/human-mcp

ملف الباحث (ORCID):
https://orcid.org/0009-0009-9839-1612

لو شغال على AI Agents أو MCP Security، جرب الكود وقولي رأيك أو افتح Issue على GitHub.

#AI #MCP #AISecurity #OpenSource #PostgreSQL #AIAgents #Research #HumanMCP

---

## 2. X / Twitter (English Technical Thread - Ready to Paste)
Attach: `Human_MCP_Hero_EN_1200x675.png` on Tweet 1

**Tweet 1/4:**
AI agents just got 17-26x faster at computer use. Our security boundaries did not.

Today I am open-sourcing Human MCP v1.0.1 (MIT) + releasing the preprint (DOI: 10.5281/zenodo.25765127): a 4-layer sovereign security kernel over Stateless MCP 2026-07-28.

0.00% ASR | 8.43ms p50 | 100% Ed25519 tamper detection.

Code + `./reproduce.sh` ($0.00 API cost):
https://github.com/ahmedissamramadan/human-mcp

**Tweet 2/4:**
Why prompt guardrails and OAuth alone fail on MCP:
- Raw MCP: 100.00% ASR | 0% tamper detection
- Guardrail-only: 40.53% ASR | 0% tamper detection
- OAuth-only: 8.88% ASR | 0% tamper detection
- Human MCP (Full): 0.00% ASR (95% Wilson CI: [0.0%, 1.12%]) | 89.3% Utility | 8.43ms p50 | 100% tamper detection

**Tweet 3/4:**
Ablations prove every layer pulls its weight:
- Drop Layer 1 (PostgreSQL 17 FORCE RLS): cross-domain memory leakage jumps 0.0% -> 94.4% ASR
- Drop Layer 2 (Tier-2 human signatures): overall ASR jumps 0.00% -> 95.0%
- Drop Taint/Sanitizer: AgentDojo ASR jumps 0.0% -> 30.0%
- Drop Layer 3 (Ed25519 receipts): latency drops 8.43ms -> 1.07ms, tamper detection drops 100% -> 0%

**Tweet 4/4:**
Everything is open-source (MIT) and reproducible locally on PostgreSQL 17 with `./reproduce.sh`.

Preprint (Zenodo DataCite DOI): https://doi.org/10.5281/zenodo.25765127
Repo: https://github.com/ahmedissamramadan/human-mcp
ORCID: https://orcid.org/0009-0009-9839-1612

Feedback, critiques, and PRs welcome.

---

## 3. Facebook Page (Artelligence) & Instagram Carousel (Egyptian Arabic)
Attach: `carousel_1080x1350/slide_01_cover.png` through `slide_08_cta.png`

هل تثق إن وكيل الذكاء الاصطناعي يبعت إيميلات أو يعدل بياناتك الشخصية لوحده؟

النهاردة بنشر رسمياً Human MCP v1.0.1: بروتوكول مفتوح المصدر وورقة بحثية مسجلة برقم DOI رسمي لحماية ذاكرة وصلاحيات وكلاء الذكاء الاصطناعي فوق MCP.

النتايج بالأرقام بعد إعادة التشغيل:
- 0.00% نسبة نجاح الهجمات (مقابل 100% في Raw MCP و 40.53% مع الحراس النصيين)
- 8.43ms متوسط زمن الاستجابة
- 100% كشف تزوير السجلات بتوقيع Ed25519 على السيرفر
- 0$ تكلفة إعادة إنتاج الاختبارات محلياً

اسحب الصور عشان تشوف المعمارية الكاملة من 4 طبقات والجدول المقارن.

الورقة البحثية (DOI): https://doi.org/10.5281/zenodo.25765127
الكود (GitHub): https://github.com/ahmedissamramadan/human-mcp

#Artelligence #AI #OpenSource #HumanMCP #AISecurity #الذكاء_الاصطناعي

---

## 4. TikTok / Instagram Reels Caption
Attach: `Human_MCP_Launch_Reel_1080x1920.mp4`

وكلاء الذكاء الاصطناعي بقت سريعة جداً... بس من غير فرامل. ده Human MCP v1.0.1: أول نواة مفتوحة المصدر من 4 طبقات بتحقق 0.00% نسبة اختراق في اختبارات MCP بزمن 8.43ms بس. اللينك والورقة البحثية في البايو (DOI: 10.5281/zenodo.25765127). #AI #HumanMCP #OpenSource #TechEgypt #AISecurity

---

## 5. Show HN (Hacker News)
**Title:** Show HN: Human MCP - 4-layer security proxy for MCP (PG17 RLS, Tier-2 sigs, Ed25519)
**URL:** https://github.com/ahmedissamramadan/human-mcp

**First Comment:**
Hi HN, I built Human MCP v1.0.1 after realizing how easily prompt injection and poisoned MCP tool descriptions cross memory boundaries and trigger irreversible actions.

It sits as a stateless MCP 2026-07-28 proxy enforcing four deterministic layers:
1. PostgreSQL 17 FORCE ROW LEVEL SECURITY across 3 compartments (personal, professional, intellectual) and 3 trust states under a NOBYPASSRLS runtime role.
2. Deterministic Tier 0/1/2 Cognitive Firewall with session taint tracking and mandatory human cryptographic approval for Tier-2 actions.
3. Server-side hash-chained Ed25519 execution receipts (outside agent memory).
4. Dual-hand execution architecture (local + Firecracker >= 1.19.0 isolated microVM).

You can reproduce all benchmark numbers (Golden Intents, RLS isolation, MCPTox N=1,348, AgentDojo) locally with `./reproduce.sh` at $0.00 API cost:
- Overall ASR drops from 100.00% (Raw MCP) / 40.53% (Guardrail-only) / 8.88% (OAuth-only) to 0.00% (95% Wilson CI: [0.0%, 1.12%]).
- Median overhead is 8.43ms (p95: 14.76ms), with 100% tamper detection.

Preprint (Zenodo DOI): https://doi.org/10.5281/zenodo.25765127
Would love technical critique on the threat model and PostgreSQL RLS design.
