# Decision Record: Human MCP v1.0 (W01 Lock & Core Architecture)

- **Original Kickoff Date:** 2026-12-27
- **v1.0 Architectural Lock Date:** 2026-12-29
- **Owner:** Ahmed Issam Ramadan (Independent Systems Architect / Founder, Artelligence, Cairo, Egypt)
- **Status:** Approved & Implemented (W01 Complete, Proceeding to Core & Benchmarks)
- **Scope Rule:** Integrated as the **single applied capstone project** inside `AI Top 1% Mastery Roadmap - Q1 2027` (12 weeks, 85 hours). Respects the side-project freeze through **2027-02-19** (no unrelated standalone SaaS builds).

## Context
- `unified-context-os` indexes `2,382` local docs (`context_os.db`, refreshed automatically).
- Five real engineering gaps were flagged during the Dec 27, 2026 readiness check:
  1. Layer isolation + OAuth 2.1 in `context-os`
  2. Cryptographic signing (`Ed25519`) for action audit logs outside the agent runtime
  3. Three-tier **Cognitive Firewall** (`Tier 0 / Tier 1 / Tier 2`)
  4. Duplicate local context-index copies and expired OAuth refresh tokens in external workspace integrations
  5. Side-project freeze discipline until Feb 19, 2027

## W01 Decisions (Locked 2026-12-27 to 2026-12-29)
1. **Paper #1 Scope (`Human MCP Core`, Layers 1-4):**
   - Defer Layers 5-8 (Sovereign A2A, Shadow Sandbox, Decision Graph, Swappable BCI Input Adapters & Cognitive Silence) to Future Work to preserve empirical rigor for USENIX SAIS '27 (Feb 4, 2027) and ACM CCS '27 Cycle 2 (Apr 19, 2027).
2. **Unified Layer 1 Schema (PostgreSQL 17 `FORCE ROW LEVEL SECURITY` 2D Matrix):**
   - **Dimension A (`compartment`):** `personal`, `professional`, `intellectual` (isolates domain contexts per OAuth/CIMD token).
   - **Dimension B (`trust_state`):** `ephemeral` (TTL scratchpad), `verified_semantic` (requires verified write flag), `sovereign_vault` (immutable human constitution/rules, strictly read-only to agents).
   - Executed under a dedicated `NOSUPERUSER NOBYPASSRLS` role (`mcp_agent_runtime`).
3. **Deterministic Layer 2 (`Cognitive Firewall`):**
   - Zero LLM calls on the enforcement path.
   - `Tier 0`: Read-only / safe lookup (auto-allow with receipt).
   - `Tier 1`: Reversible local draft / scratch write (allow with receipt).
   - `Tier 2`: External broadcast, destructive mutation, sensitive path write, exfiltration sink, tainted mutation, or unknown action (fail-closed; requires `human_sovereign` Ed25519 signature bound to exact `args_sha256` + single-use nonce).
4. **Server-Side Layer 3 (`Ed25519` Hash-Chained Execution Receipts):**
   - Signed outside the agent runtime inside `human-mcp-core`, closing IETF `draft-stone-aivs-01` Section 9.2 self-logging forgery.
   - Persisted in an append-only PostgreSQL table `evidence_receipts` protected by a `BEFORE UPDATE OR DELETE` trigger.
5. **Dual-Hand Layer 4:**
   - `LocalHand`: Supervised local execution on MacBook Air M1 with environment secret scrubbing.
   - `FirecrackerCloudHand`: Untrusted tool execution specifying Firecracker `>= 1.19.0` microVM isolation (no shared-kernel Docker fallback, avoiding `CVE-2026-31431`); executes via an isolated restricted runner on macOS arm64 during local evaluation.
6. **Protocol Target:**
   - Stateless **MCP `2026-07-28`** (`params._meta["io.modelcontextprotocol/protocolVersion"]`, `server/discover`, `Mcp-Method` & `Mcp-Name` HTTP headers, CIMD OAuth 2.1, no stateful `Mcp-Session-Id` / `initialize` handshake).
7. **Primary-Source Truth Corrections Locked:**
   - **OpenAI Skydive (`openai.com/index/meet-skydive/`, Dec 14, 2026; Windows Dec 18, 2026):** Headline `"over 10x faster"`; action response time **`17x` (Default) / `26x` (Fastest)**; **OSWorld 2.1** task completion **`~2 min` vs `11 min` (`>5x faster`)**. Powered by **`GPT-6.1 Terra`** (part of the `GPT-6` family). No public Developer API; no default VM sandbox.
   - **Neuralink (`neuralink.com/updates/`):** Nov 25, 2026 FDA IDE approval for **LINK Pivotal Study** (`NCT07990801`, investigational only, NOT commercial marketing approval); `"over 30 implanted participants"` verified verbatim; Dec 23, 2026 first pivotal surgery at University of Miami Miller School of Medicine. No public Developer API/SDK.
   - **warmwind (`warmwind.com`, `ILJztC2maYQ`):** Marketed as `"The Operating System for AI."`, officially titled `"warmwind - The European enterprise AI execution platform"` (eva AG, Jena, Germany). Technically a cloud GUI automation & virtual desktop worker layer, NOT a bare-metal OS kernel. Does NOT publicly claim Firecracker; Human MCP Layer 4B specifies open-source Firecracker `>= 1.19.0` directly.

## Non-Goals (For W01 / Autonomous Local Phase)
- Zero autonomous posting, emailing, billing, account creation, remote `git push`, or destructive cloud mutations.
- Zero paid LLM API calls during local reproducible benchmark runs.
