#!/usr/bin/env python3
"""
Publish the 100% English Human MCP v1.0.1 flagship PDF Carousel post to LinkedIn.
"""

import json
import ssl
import urllib.request
import urllib.error
from pathlib import Path

CONFIG_FILE = Path("/Users/ahmedissamramadan/.gemini/antigravity/scratch/tools/hubs/linkedin_hub/config.json")
KIT_DIR = Path(__file__).resolve().parent
PDF_PATH = KIT_DIR / "Human_MCP_Carousel_EN_1080x1350.pdf"

CAPTION = """AI agents just got 17-26x faster at computer use. Our security boundaries did not.

When you connect an autonomous agent directly to raw MCP, a single indirect prompt injection or poisoned tool description can cross memory domains and execute irreversible external actions under your identity.

Today I am open-sourcing Human MCP v1.0.1 (MIT) and releasing the technical preprint (DataCite DOI: 10.5281/zenodo.25765127): a sovereign 4-layer protocol kernel enforcing deterministic security outside the agent loop over Stateless MCP 2026-07-28.

Four deterministic enforcement layers:
1. Memory Isolation: PostgreSQL 17 FORCE ROW LEVEL SECURITY separating Personal, Professional, and Intellectual vaults across 3 trust states under a NOBYPASSRLS runtime role.
2. Cognitive Firewall: Deterministic Tier 0/1/2 gating with dynamic session taint tracking, tool sanitization, and mandatory human Ed25519 signatures for irreversible Tier-2 actions.
3. Execution Receipts: Server-side hash-chained Ed25519 proofs signed outside agent memory.
4. Dual-Hand Execution: Clean split between local desktop execution and isolated Firecracker (>= 1.19.0) microVMs.

Measured benchmark results (Golden Intents, RLS isolation, AgentDojo, MCPTox N=1,348):
- Raw MCP: 100.00% ASR | 0% tamper detection
- Guardrail-only MCP: 40.53% ASR | 0% tamper detection
- OAuth-only MCP: 8.88% ASR | 0% tamper detection
- Human MCP (Full): 0.00% ASR (95% Wilson CI: [0.0%, 1.12%]) | 89.3% benign utility | 8.43ms p50 latency (14.76ms p95) | 100% tamper detection

Ablations confirm every layer pulls its weight:
- Dropping Layer 1 (-RLS) jumps cross-domain leakage from 0.0% to 94.4%.
- Dropping Tier-2 human signatures jumps overall ASR from 0.00% to 94.97%.
- Dropping taint tracking/sanitization jumps AgentDojo ASR to 30.0%.
- Dropping Ed25519 receipts lowers p50 latency from 8.43ms to 1.07ms but eliminates tamper detection (0%).

Every number is reproducible locally on PostgreSQL 17 via ./reproduce.sh at $0.00 API cost.

Preprint (Zenodo DOI):
https://doi.org/10.5281/zenodo.25765127

Open-Source Repository (MIT):
https://github.com/ahmedissamramadan/human-mcp

ORCID:
https://orcid.org/0009-0009-9839-1612

If you are building MCP servers, agent runtimes, or AI security infrastructure, I would welcome technical critique and PRs.

#AISecurity #MCP #ModelContextProtocol #PostgreSQL #OpenSource #AIAgents #SystemsEngineering #Research #HumanMCP"""

assert "\u2014" not in CAPTION, "Em dash found in English LinkedIn caption!"

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def li_req(url: str, token: str, method: str = "POST", data=None, content_type="application/json", version="202608"):
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": version,
    }
    if content_type:
        headers["Content-Type"] = content_type
    body = json.dumps(data).encode("utf-8") if isinstance(data, dict) else data
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, context=CTX) as resp:
            raw = resp.read().decode("utf-8")
            return {
                "ok": True,
                "status": resp.status,
                "restli_id": resp.headers.get("x-restli-id"),
                "body": json.loads(raw) if raw else {},
            }
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            err = json.loads(raw)
        except Exception:
            err = raw
        return {"ok": False, "status": e.code, "error": err}


def upload_binary(upload_url: str, token: str, file_path: Path, mime: str):
    req = urllib.request.Request(
        upload_url,
        data=file_path.read_bytes(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": mime},
        method="PUT",
    )
    with urllib.request.urlopen(req, context=CTX) as resp:
        return {"ok": True, "status": resp.status}


def main():
    cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    token = cfg["access_token"]
    author = cfg["user_urn"]

    init_doc = li_req(
        "https://api.linkedin.com/rest/documents?action=initializeUpload",
        token,
        data={"initializeUploadRequest": {"owner": author}},
    )
    assert init_doc["ok"], f"Doc init failed: {init_doc}"
    val = init_doc["body"]["value"]
    upload_binary(val["uploadUrl"], token, PDF_PATH, "application/pdf")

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
                "title": "Human MCP v1.0.1: Sovereign 4-Layer Security Kernel for AI Agents",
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
