# Human MCP: 4-Week Awareness Campaign & v1.1 -> v2.0 Continuation Roadmap

**Author:** Ahmed Issam Ramadan (`ORCID: 0009-0009-9839-1612`)
**Current Baseline:** `v1.0.1` (`DOI: 10.5281/zenodo.25765127`, `github.com/ahmedissamramadan/human-mcp`)
**Target Academic Deadlines:**
- **USENIX SAIS '27:** Paper submission Feb 4, 2027 (AoE)
- **ACM CCS 2027 (Cycle 2):** Abstract Apr 12, 2027 | Paper Apr 19, 2027 (AoE)

---

## Part 1: 4-Week English Awareness Series (LinkedIn + X)

Every post is technical, evidence-first, English-only, and links back to the DOI and reproducible repo.

### Week 1 (Dec 29, 2026 - LIVE): The Full Preprint & Scale of the Problem
- **Asset:** Native 5-page `paper/human_mcp_sais2027.pdf` + 8-slide English Carousel (`Human_MCP_Carousel_EN_1080x1350.pdf`).
- **Core Thesis:** Computer-use agents hit 17-26x speed while MCP security still relies on probabilistic prompt guardrails.

### Week 2 (Jan 5, 2027): Layer 1 Deep Dive - Why Prompt-Level Memory Isolation Always Fails
- **Hook:** "If your agent's memory boundary lives inside a system prompt, you do not have a memory boundary."
- **Data Point:** Dropping PostgreSQL 17 `FORCE ROW LEVEL SECURITY` (`-RLS` ablation) jumps cross-domain memory leakage from `0.0%` to `94.4%` ASR.
- **Technical Takeaway:** Transaction-scoped `SET LOCAL` under a `NOBYPASSRLS` runtime role moves isolation from probabilistic LLM compliance to deterministic database enforcement.

### Week 3 (Jan 12, 2027): Layer 2 & 3 Deep Dive - The 7.36ms Cost of Cryptographic Accountability
- **Hook:** "OAuth tells you who connected the tool. It does not tell you whether the human actually approved the action."
- **Data Point:** OAuth-only still suffers `8.88%` ASR and `0%` tamper detection; Guardrail-only suffers `40.53%` ASR. Adding Tier-2 human signatures + server-side hash-chained `Ed25519` receipts drops ASR to `0.00%` (`95% Wilson CI: [0.0%, 1.12%]`) and raises tamper detection to `100%` for only `7.36ms` signing/persistence cost (`8.43ms` total p50 vs `1.07ms` without receipts).

### Week 4 (Jan 19, 2027): The Macro Vision - From Autonomous Agents to Future BCI Boundaries
- **Hook:** "Today's agents touch your inbox and bank. Tomorrow's interfaces will sit closer to human intent than any keyboard."
- **Data Point:** Neuralink's LINK Pivotal Study (`NCT07990801`) crossed 30+ implanted participants with its first pivotal surgery on Dec 23, 2026, while desktop agents run 17-26x faster.
- **Core Thesis:** We need a sovereign, cryptographically verifiable Human-MCP boundary standardized NOW, before high-bandwidth autonomous loops become irreversible infrastructure.

---

## Part 2: Building Beyond v1.0.1 (Engineering & Research Continuation)

Do not stop at `v1.0.1`. Execute these 4 concrete milestones in order to dominate USENIX SAIS '27, ACM CCS '27, and real-world developer adoption:

### Milestone A (Week of Jan 2, 2027): Drop-In Developer CLI (`human-mcp wrap`) + PyPI Package
- Package `human-mcp-core` for `pip install human-mcp`.
- Add `human-mcp wrap -- <any-mcp-server-command>` so any Claude Desktop, Cursor, or Antigravity user can wrap an existing stdio/HTTP MCP server in 30 seconds with PostgreSQL RLS + Tier-2 gating + Ed25519 receipts.
- Goal: Turn the paper from a research artifact into a tool engineers install and star on GitHub.

### Milestone B (Week of Jan 9, 2027): Live Multi-LLM Adaptive Evaluation Harness (`v1.1.0`)
- Extend `benchmarks/run_benchmarks.py` with an optional `--live-llm` mode running real frontier models (e.g., Gemini, Claude, GPT) through the live `human-mcp-core` proxy against AgentDojo and adaptive prompt-injection attacks.
- Close the single biggest anticipated reviewer objection ("deterministic replay only") before the Feb 4, 2027 USENIX SAIS '27 deadline.

### Milestone C (Week of Jan 18, 2027): Hardware-Backed Tier-2 Approval (Passkey / WebAuthn) + Live Firecracker Runner
- Add WebAuthn / Touch ID browser approval bridge for Tier-2 signatures (replacing manual CLI key signing for real end-users).
- Add a real Linux Firecracker `>= 1.19.0` execution driver test suite in CI / Linux runner for Layer 4B empirical cold-start measurements.

### Milestone D (Jan 25 - Feb 4, 2027): arXiv Preprint + USENIX SAIS '27 Double-Blind Submission
- Update `human_mcp_sais2027_double_blind.pdf` with `v1.1.0` live-LLM + Firecracker numbers.
- Submit to **arXiv (`cs.CR` / `cs.AI`)** for broad academic indexing and Google Scholar citation tracking.
- Submit the double-blind manuscript to **USENIX SAIS '27** before Feb 4, 2027 AoE, then iterate for **ACM CCS 2027** (Apr 19, 2027).
