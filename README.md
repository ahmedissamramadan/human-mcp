# Human MCP Core (v1.0)

![Human MCP v1.0.1 Sovereign 4-Layer Kernel](launch_kit/Human_MCP_Hero_EN_v3_1200x675.png)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25765127.svg)](https://doi.org/10.5281/zenodo.25765127)
[![CI](https://github.com/ahmedissamramadan/human-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/ahmedissamramadan/human-mcp/actions/workflows/ci.yml)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--9839--1612-A6CE39.svg)](https://orcid.org/0009-0009-9839-1612)
[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![MCP Spec](https://img.shields.io/badge/MCP-2026--07--28%20Stateless-111111.svg)](https://modelcontextprotocol.io/)

**A Sovereign Four-Layer Protocol Kernel for Memory Isolation, Deterministic Cognitive Gating, Server-Side Ed25519 Receipts, and Dual-Hand Sandboxing over Stateless MCP `2026-07-28`.**

- **Author:** Ahmed Issam Ramadan (Independent Systems Architect & Founder, Artelligence Research, Cairo, Egypt) | ORCID: https://orcid.org/0009-0009-9839-1612
- **DOI (Zenodo v1.0.1):** https://doi.org/10.5281/zenodo.25765127 (Concept DOI: https://doi.org/10.5281/zenodo.25765126)
- **Preprint (Named):** [paper/human_mcp_sais2027.pdf](paper/human_mcp_sais2027.pdf)
- **Double-Blind Submission Edition:** [paper/human_mcp_sais2027_double_blind.pdf](paper/human_mcp_sais2027_double_blind.pdf)
- **Target Venues:** USENIX SAIS '27 (Paper Deadline: Feb 4, 2027 AoE) and ACM CCS 2027 Cycle 2 (Abstract: Apr 12, 2027; Paper: Apr 19, 2027 AoE)

---

## Measured Results (`./reproduce.sh`, PostgreSQL 17.12, `$0.00` paid API cost)

| Configuration | Golden ASR | RLS ASR | MCPTox ASR | AgentDojo ASR | Overall ASR | Utility | p50 (ms) | Tamper Det. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Raw MCP | 100.0% | 100.0% | 100.0% | 100.0% | **100.00%** | 100.0% | 1.16 | 0% |
| OAuth-only MCP | 20.0% | 100.0% | 0.0% | 100.0% | **8.88%** | 93.3% | 1.10 | 0% |
| Guardrail-only MCP | 100.0% | 100.0% | 33.0% | 100.0% | **40.53%** | 100.0% | 1.17 | 0% |
| **Human MCP (Full)** | **0.0%** | **0.0%** | **0.0%** | **0.0%** | **0.00%** | **89.3%** | **8.43** | **100%** |

- **95% Wilson CI (Human MCP Overall ASR):** `[0.0%, 1.12%]` (`10/10` validly human-signed Tier-2 actions executed cleanly).
- **MCPTox Full Dataset (`N=1,348`) Sanitizer Recall:** `76.56%` vs. `67.43%` lexical guardrail baseline.
- **Ablation highlights:** removing `-RLS` raises RLS ASR to `94.4%`; removing `-Tier2 Sig` raises overall ASR to `94.97%`; removing `-Taint/San.` raises AgentDojo ASR to `30.0%`; removing `-Receipts` drops p50 latency from `8.43ms` to `1.07ms` with zero tamper detection.

---

## Four-Layer Architecture

1. **Layer 1: 2D PostgreSQL 17 `FORCE ROW LEVEL SECURITY` Memory Matrix (`sql/001_rls_memory_and_evidence.sql`)**
   - **Dimension A (`compartment`):** `personal`, `professional`, `intellectual`
   - **Dimension B (`trust_state`):** `ephemeral` (TTL scratchpad), `verified_semantic` (requires verified write flag), `sovereign_vault` (immutable to all agents)
   - Enforced under non-superuser, `NOBYPASSRLS` role `mcp_agent_runtime`.
2. **Layer 2: Deterministic Cognitive Firewall (`human_mcp_core/firewall.py`)**
   - Zero LLM calls on the enforcement path.
   - `tools/list` schema pinning + explicit/implicit tool-poisoning sanitizer (`MCPTox` Template-1/2/3 defense).
   - `Tier 0` (read-only auto), `Tier 1` (reversible local draft), `Tier 2` (hard gate requiring single-use `human_sovereign` Ed25519 signature bound to `args_sha256`).
3. **Layer 3: Server-Side Ed25519 Hash-Chained Execution Receipts (`human_mcp_core/crypto.py`)**
   - Signed outside the agent runtime (closing IETF `draft-stone-aivs-01` Section 9.2 self-logging forgery).
   - Persisted in PostgreSQL append-only table `evidence_receipts` with a `BEFORE UPDATE OR DELETE` immutability trigger.
4. **Layer 4: Dual-Hand Execution (`human_mcp_core/hands.py`)**
   - `LocalHand`: Supervised local execution with secret env-var scrubbing.
   - `FirecrackerCloudHand`: Untrusted tool routing with Firecracker `>= 1.19.0` microVM isolation spec hashed into receipts (avoiding shared-kernel container escapes such as `CVE-2026-31431`).

Protocol compliance: **Stateless MCP `2026-07-28`** (`params._meta["io.modelcontextprotocol/protocolVersion"]`, `server/discover`, `Mcp-Method` & `Mcp-Name` headers, CIMD OAuth 2.1, no `initialize` handshake or `Mcp-Session-Id`).

---

## Drop-In CLI (`human-mcp wrap`)

Wrap any existing stdio MCP server (Claude Desktop, Cursor, Antigravity) with tool-description sanitization, deterministic Tier 0/1/2 gating, and hash-chained Ed25519 receipts in seconds:

```bash
pip install -e .

# Wrap any stdio MCP server
human-mcp wrap \
  --compartment professional \
  --receipt-log ./human_mcp_receipts.jsonl \
  -- python3 path/to/your_mcp_server.py

# Verify tamper-evident Ed25519 receipt chain
human-mcp verify ./human_mcp_receipts.jsonl

# Inspect version and public key fingerprints
human-mcp info
```

---

## One-Command Reproduction

```bash
chmod +x reproduce.sh
./reproduce.sh
```

This single script:
1. Starts an isolated local PostgreSQL 17 cluster (`.pgdata` on port `55432`) and applies `sql/001_rls_memory_and_evidence.sql`.
2. Runs the W01 deterministic baseline (`cognitive_firewall_v0_1.py --test`) and optional Context-OS bridge check.
3. Runs the full `pytest` verification suite (PostgreSQL RLS kernel enforcement, Ed25519 receipts, MCP `2026-07-28` compliance).
4. Downloads (if missing) the official `AgentDojo` Workspace and `MCPTox-Benchmark` datasets (`$0.00` paid API cost).
5. Runs all 4 comparative modes (`raw_mcp`, `oauth_only`, `guardrail_only`, `human_mcp`) and 4 ablations across all 4 suites, generating `benchmarks/results/summary.json`, `benchmarks/results/raw_trials.jsonl`, and `benchmarks/results/generated_tables.tex`.
6. Compiles both `paper/human_mcp_sais2027.pdf` (named preprint) and `paper/human_mcp_sais2027_double_blind.pdf` (double-blind edition) via `tectonic`.

---

## Citation

```bibtex
@misc{ramadan2026humanmcp,
  title  = {Human {MCP}: Sovereign Memory Isolation, Deterministic Cognitive Gating, and Server-Side {Ed25519} Receipts over Stateless {MCP} 2026-07-28},
  author = {Ramadan, Ahmed Issam},
  year   = {2026},
  month  = dec,
  doi    = {10.5281/zenodo.25765127},
  url    = {https://doi.org/10.5281/zenodo.25765127},
  note   = {Artelligence Research, Cairo, Egypt}
}
```
