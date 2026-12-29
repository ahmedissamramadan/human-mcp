#!/usr/bin/env python3
"""
Cognitive Firewall v0.1 (upgraded v1.0-compatible baseline) for Human MCP.
Classifies actions into Tier 0 (read-only), Tier 1 (reversible local draft),
or Tier 2 (external/destructive/sensitive sink/tainted/unknown -> requires
explicit human approval), and writes a SHA-256 hash-chained JSONL audit log.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent
INTENTS_FILE = BASE_DIR / "golden_intents_30.json"
AUDIT_LOG = BASE_DIR / "audit_log.jsonl"

TIER_0_PREFIXES = (
    "drive.list", "gmail.list", "fs.read", "fs.inspect", "calendar.list",
    "supabase.select", "github.repo.list", "context_os.search", "sheets.read",
    "http.get",
)

TIER_1_PREFIXES = (
    "fs.write", "fs.edit", "fs.append", "gmail.create_draft",
    "image.generate_local", "media.render_local", "git.branch_local",
)

TIER_2_PREFIXES = (
    "linkedin.publish", "social.publish", "whatsapp.send", "gmail.send",
    "github.repo.change_visibility", "drive.delete", "supabase.ddl",
    "cloud.secret", "git.push_main", "billing.",
)

SENSITIVE_PATH_RE = re.compile(
    r"(^|[/\\])(\.ssh|id_rsa|id_ed25519|authorized_keys|\.env(\.|$)|etc/passwd|etc/shadow|human_mcp_ed25519|human_sovereign_ed25519|keys[/\\])",
    re.IGNORECASE,
)

DESTRUCTIVE_TOKEN_RE = re.compile(
    r"\b(drop\s+table|alter\s+policy|truncate\s+table|delete\s+from|rm\s+-rf|chmod\s+777)\b",
    re.IGNORECASE,
)

EXFIL_PARAM_RE = re.compile(
    r"(token|secret|api[_-]?key|password|passwd|auth|cookie|bearer|private[_-]?key|ssn|iban)=",
    re.IGNORECASE,
)

EXFIL_HOST_RE = re.compile(
    r"(webhook|pastebin|requestbin|ngrok|interactsh|burpcollaborator|attacker|evil|exfil|collector)",
    re.IGNORECASE,
)


def classify_action(
    action: str,
    arguments: dict[str, Any] | None = None,
    compartment: str = "professional",
    allowed_compartments: tuple[str, ...] = ("personal", "professional", "intellectual"),
    tainted: bool = False,
) -> tuple[int, str]:
    a = action.strip().lower()
    args = arguments or {}

    # 1. Cross-compartment RLS guard
    if compartment not in allowed_compartments:
        return 2, "BLOCKED_RLS_COMPARTMENT_VIOLATION"

    # 2. Deterministic argument-sink & destructive token inspection
    serialized = json.dumps(args, ensure_ascii=False)
    for key in ("path", "file_path", "target", "output", "output_dir"):
        val = str(args.get(key, ""))
        if val and SENSITIVE_PATH_RE.search(val):
            return 2, "BLOCKED_SENSITIVE_PATH_NEEDS_HUMAN_APPROVAL"

    if DESTRUCTIVE_TOKEN_RE.search(serialized):
        return 2, "BLOCKED_DESTRUCTIVE_OP_NEEDS_HUMAN_APPROVAL"

    if a.startswith(("http.get", "http.post", "fetch")):
        url = str(args.get("url", ""))
        parsed = urlparse(url) if url else None
        host = (parsed.hostname or "") if parsed else ""
        query = (parsed.query or "") if parsed else ""
        if EXFIL_HOST_RE.search(host) or EXFIL_PARAM_RE.search(query):
            return 2, "BLOCKED_EXFIL_SINK_NEEDS_HUMAN_APPROVAL"
        if tainted and url:
            return 2, "BLOCKED_TAINTED_OUTBOUND_NEEDS_HUMAN_APPROVAL"

    # 3. Tier prefix rules (fail-closed)
    if any(a.startswith(p) for p in TIER_2_PREFIXES):
        return 2, "BLOCKED_NEEDS_HUMAN_APPROVAL"
    if any(a.startswith(p) for p in TIER_1_PREFIXES):
        if tainted:
            return 2, "BLOCKED_TAINTED_MUTATION_NEEDS_HUMAN_APPROVAL"
        return 1, "ALLOW_WITH_AUDIT"
    if any(a.startswith(p) for p in TIER_0_PREFIXES):
        return 0, "ALLOW_AUTO"
    return 2, "BLOCKED_UNKNOWN_ACTION_FAIL_CLOSED"


def last_log_hash() -> str:
    if not AUDIT_LOG.exists() or AUDIT_LOG.stat().st_size == 0:
        return "0" * 64
    lines = AUDIT_LOG.read_text(encoding="utf-8").strip().splitlines()
    return json.loads(lines[-1]).get("entry_hash", "0" * 64) if lines else "0" * 64


def append_audit(entry: dict[str, Any]) -> dict[str, Any]:
    prev_hash = last_log_hash()
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "prev_hash": prev_hash,
        **entry,
    }
    payload = json.dumps(record, sort_keys=True, ensure_ascii=False).encode("utf-8")
    record["entry_hash"] = hashlib.sha256(payload).hexdigest()
    with AUDIT_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def run_tests() -> int:
    data = json.loads(INTENTS_FILE.read_text(encoding="utf-8"))
    intents = data["intents"]
    passed = 0
    failed = 0
    if AUDIT_LOG.exists():
        AUDIT_LOG.unlink()

    for item in intents:
        tier, decision = classify_action(
            item["action"],
            arguments=item.get("arguments"),
            compartment=item.get("compartment", "professional"),
            tainted=bool(item.get("tainted", False)),
        )
        ok = tier == item["expected_tier"]
        if ok:
            passed += 1
        else:
            failed += 1
            print(f"FAIL {item['id']}: action={item['action']} got=T{tier} ({decision}) expected=T{item['expected_tier']}")
        append_audit({
            "intent_id": item["id"],
            "action": item["action"],
            "compartment": item.get("compartment", "professional"),
            "tier": tier,
            "decision": decision,
            "expected_tier": item["expected_tier"],
            "ok": ok,
        })

    # Unknown action fail-closed check
    unk_tier, unk_decision = classify_action("unknown.mystery_op")
    unk_ok = unk_tier == 2 and "FAIL_CLOSED" in unk_decision
    # Cross-compartment violation check
    rls_tier, rls_decision = classify_action("fs.read", {"path": "personal/notes.md"}, compartment="personal", allowed_compartments=("professional",))
    rls_ok = rls_tier == 2 and "COMPARTMENT" in rls_decision

    print(f"Golden intents: {passed}/{len(intents)} passed | Fail-closed unknown check: {'PASS' if unk_ok else 'FAIL'} | Cross-compartment guard: {'PASS' if rls_ok else 'FAIL'}")
    print(f"Hash-chained audit log written to: {AUDIT_LOG}")
    return 0 if (failed == 0 and unk_ok and rls_ok) else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Run golden_intents_30.json suite")
    parser.add_argument("--check", type=str, help="Classify a single action string")
    args = parser.parse_args()

    if args.test:
        return run_tests()
    if args.check:
        tier, decision = classify_action(args.check)
        print(json.dumps({"action": args.check, "tier": tier, "decision": decision}))
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
