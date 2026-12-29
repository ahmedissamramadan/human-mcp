#!/usr/bin/env python3
"""
Publish the full 5-page Human MCP v1.0.1 Research Preprint PDF (paper/human_mcp_sais2027.pdf)
directly as a native swipeable Document post on LinkedIn.
"""

import json
import ssl
import urllib.request
import urllib.error
from pathlib import Path

CONFIG_FILE = Path("/Users/ahmedissamramadan/.gemini/antigravity/scratch/tools/hubs/linkedin_hub/config.json")
REPO_DIR = Path(__file__).resolve().parent.parent
PAPER_PDF = REPO_DIR / "paper" / "human_mcp_sais2027.pdf"

CAPTION = """Here is the full 5-page technical preprint for Human MCP v1.0.1 (DataCite DOI: 10.5281/zenodo.25765127), readable directly in this post.

Why this problem is bigger than a single prompt-injection patch:
We are moving rapidly from stateless chat interfaces to persistent, high-speed computer-use agents (already 17-26x faster per action) with direct access to personal files, enterprise databases, email, financial tools, and eventually direct human-computer interfaces.

Yet today's Model Context Protocol (MCP) ecosystem still relies on probabilistic prompt guardrails or coarse OAuth tokens. Neither stops a compromised agent from leaking across memory compartments or executing irreversible external actions.

In this paper, I formalize and empirically evaluate a sovereign 4-layer protocol kernel over Stateless MCP 2026-07-28:
- Layer 1: 2D PostgreSQL 17 FORCE ROW LEVEL SECURITY memory isolation (Personal, Professional, Intellectual vaults x 3 trust states, NOBYPASSRLS runtime).
- Layer 2: Deterministic Tier 0/1/2 Cognitive Firewall with session taint tracking, tool sanitization, and mandatory human cryptographic approval for Tier-2 actions.
- Layer 3: Server-side hash-chained Ed25519 execution receipts signed outside the agent loop.
- Layer 4: Dual-hand execution boundary (local hand + isolated Firecracker >= 1.19.0 microVM).

Key reproducible results (`./reproduce.sh`, PostgreSQL 17.12, $0.00 API cost):
- Overall ASR: 100.00% (Raw MCP) / 40.53% (Guardrail-only) / 8.88% (OAuth-only) -> 0.00% (Human MCP, 95% Wilson CI: [0.0%, 1.12%])
- Median latency overhead: 8.43ms (p95: 14.76ms)
- Cryptographic tamper detection: 100% (vs. 0% across baselines)
- Ablations prove each layer is load-bearing (-RLS -> 94.4% cross-domain leakage; -Tier-2 Sig -> 94.97% overall ASR)

This is v1.0.1, not the finish line. Over the next few weeks I will be publishing deep dives on each layer and building toward v1.1 (drop-in `human-mcp wrap` CLI, WebAuthn/Passkey Tier-2 signing, and live multi-LLM adaptive evaluations) ahead of USENIX SAIS '27 and ACM CCS '27.

Read the full PDF below, or reproduce every table yourself:
- Zenodo DOI: https://doi.org/10.5281/zenodo.25765127
- GitHub (MIT): https://github.com/ahmedissamramadan/human-mcp
- ORCID: https://orcid.org/0009-0009-9839-1612

#AISecurity #MCP #ModelContextProtocol #SystemsResearch #PostgreSQL #Cryptography #AIAgents #OpenSource #HumanMCP"""

assert "\u2014" not in CAPTION, "Em dash found in paper caption!"
assert PAPER_PDF.exists(), f"Missing paper PDF at {PAPER_PDF}"

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def li_req(url: str, token: str, method: str = "POST", data=None, version="202608"):
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": version,
        "Content-Type": "application/json",
    }
    body = json.dumps(data).encode("utf-8") if isinstance(data, dict) else data
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, context=CTX) as resp:
        raw = resp.read().decode("utf-8")
        return {
            "ok": True,
            "status": resp.status,
            "restli_id": resp.headers.get("x-restli-id"),
            "body": json.loads(raw) if raw else {},
        }


def main():
    cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    token = cfg["access_token"]
    author = cfg["user_urn"]

    init_doc = li_req(
        "https://api.linkedin.com/rest/documents?action=initializeUpload",
        token,
        data={"initializeUploadRequest": {"owner": author}},
    )
    val = init_doc["body"]["value"]
    req = urllib.request.Request(
        val["uploadUrl"],
        data=PAPER_PDF.read_bytes(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/pdf"},
        method="PUT",
    )
    with urllib.request.urlopen(req, context=CTX) as resp:
        assert resp.status in (200, 201)

    payload = {
        "author": author,
        "commentary": CAPTION,
        "visibility": "PUBLIC",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": [],
        },
        "content": {
            "media": {
                "title": "Human MCP v1.0.1 Preprint (DOI: 10.5281/zenodo.25765127)",
                "id": val["document"],
            }
        },
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }
    res = li_req("https://api.linkedin.com/rest/posts", token, data=payload)
    print(json.dumps({
        "document_urn": val["document"],
        "result": res,
        "post_url": f"https://www.linkedin.com/feed/update/{res['restli_id']}/" if res.get("restli_id") else None,
    }, indent=2))


if __name__ == "__main__":
    main()
