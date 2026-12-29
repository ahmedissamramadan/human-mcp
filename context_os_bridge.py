#!/usr/bin/env python3
"""
Human MCP v1.0 · W02 Bridge
- Enforces Cognitive Firewall v0.1 (Tier 0 read-only ONLY for context_os bridge)
- Queries unified-context-os/context_os.db strictly in READ-ONLY SQLite URI mode
- Signs every audit entry with a real Ed25519 keypair (stored locally in keys/)
Run:
  uv run --with cryptography python3 context_os_bridge.py --test
"""

import argparse
import base64
import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from cognitive_firewall_v0_1 import classify_action

BASE_DIR = Path(__file__).resolve().parent
KEYS_DIR = BASE_DIR / "keys"
PRIV_KEY_FILE = KEYS_DIR / "human_mcp_ed25519.pem"
PUB_KEY_FILE = KEYS_DIR / "human_mcp_ed25519.pub.pem"
SIGNED_LOG = BASE_DIR / "signed_audit_log.jsonl"
CONTEXT_DB = Path(
    os.getenv(
        "HUMAN_MCP_CONTEXT_DB",
        str(BASE_DIR.parent / "unified-context-os" / "context_os.db"),
    )
)


def load_or_create_keypair() -> Ed25519PrivateKey:
    KEYS_DIR.mkdir(parents=True, exist_ok=True)
    if PRIV_KEY_FILE.exists():
        return serialization.load_pem_private_key(PRIV_KEY_FILE.read_bytes(), password=None)
    priv = Ed25519PrivateKey.generate()
    PRIV_KEY_FILE.write_bytes(
        priv.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    PUB_KEY_FILE.write_bytes(
        priv.public_key().public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )
    return priv


def append_signed_audit(priv: Ed25519PrivateKey, action: str, query: str, result_count: int, tier: int, decision: str) -> dict:
    prev_hash = "0" * 64
    if SIGNED_LOG.exists() and SIGNED_LOG.stat().st_size > 0:
        last_line = SIGNED_LOG.read_text(encoding="utf-8").strip().splitlines()[-1]
        prev_hash = json.loads(last_line).get("entry_hash", prev_hash)

    body = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "prev_hash": prev_hash,
        "action": action,
        "query": query,
        "tier": tier,
        "decision": decision,
        "result_count": result_count,
    }
    canonical = json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    entry_hash = hashlib.sha256(canonical).hexdigest()
    sig_b64 = base64.b64encode(priv.sign(canonical)).decode("ascii")
    record = {**body, "entry_hash": entry_hash, "ed25519_sig": sig_b64}
    with SIGNED_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def verify_log_signatures() -> tuple[bool, int]:
    if not SIGNED_LOG.exists() or not PUB_KEY_FILE.exists():
        return False, 0
    pub = serialization.load_pem_public_key(PUB_KEY_FILE.read_bytes())
    prev = "0" * 64
    count = 0
    for line in SIGNED_LOG.read_text(encoding="utf-8").strip().splitlines():
        rec = json.loads(line)
        sig = base64.b64decode(rec.pop("ed25519_sig"))
        ehash = rec.pop("entry_hash")
        if rec["prev_hash"] != prev:
            return False, count
        canonical = json.dumps(rec, sort_keys=True, ensure_ascii=False).encode("utf-8")
        if hashlib.sha256(canonical).hexdigest() != ehash:
            return False, count
        pub.verify(sig, canonical)
        prev = ehash
        count += 1
    return True, count


def search_context(query: str, limit: int = 5) -> list[dict]:
    action = "context_os.search"
    tier, decision = classify_action(action)
    priv = load_or_create_keypair()
    if tier != 0:
        append_signed_audit(priv, action, query, 0, tier, decision)
        raise PermissionError(f"Blocked by firewall: {decision}")

    uri = f"file:{CONTEXT_DB}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT d.id, d.source, d.title, d.category, d.updated_at
        FROM documents_fts f
        JOIN documents d ON d.id = f.rowid
        WHERE documents_fts MATCH ?
        ORDER BY rank
        LIMIT ?
        """,
        (query, limit),
    )
    rows = [
        {"id": r[0], "source": r[1], "title": r[2], "category": r[3], "updated_at": r[4]}
        for r in cur.fetchall()
    ]
    conn.close()
    append_signed_audit(priv, action, query, len(rows), tier, decision)
    return rows


def run_test() -> int:
    if SIGNED_LOG.exists():
        SIGNED_LOG.unlink()
    r1 = search_context("Artelligence", limit=3)
    r2 = search_context("WASL", limit=3)
    # Confirm Tier 2 is blocked by firewall
    t2_tier, t2_dec = classify_action("drive.delete")
    ok_sig, count = verify_log_signatures()
    print(f"Search 'Artelligence': {len(r1)} hits | Search 'WASL': {len(r2)} hits")
    for row in (r1 + r2)[:4]:
        print(f"  - [{row['source']}] {row['title']} ({row['updated_at'][:10]})")
    print(f"Ed25519 signature + hash-chain verify: {'PASS' if ok_sig else 'FAIL'} ({count} entries)")
    print(f"Tier-2 block check (drive.delete): {'PASS' if t2_tier == 2 else 'FAIL'} ({t2_dec})")
    return 0 if (ok_sig and count == 2 and t2_tier == 2) else 1


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--test", action="store_true")
    p.add_argument("--query", type=str)
    p.add_argument("--limit", type=int, default=5)
    args = p.parse_args()
    if args.test:
        return run_test()
    if args.query:
        print(json.dumps(search_context(args.query, args.limit), ensure_ascii=False, indent=2))
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
