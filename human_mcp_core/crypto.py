"""Server-side Ed25519 receipt signing and Human Sovereign Tier-2 approval tokens."""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

GENESIS_HASH = "0" * 64


def canonical_bytes(obj: Any) -> bytes:
    """Deterministic RFC 8785-style canonical JSON bytes."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str).encode("utf-8")


def sha256_hex(obj: Any) -> str:
    if isinstance(obj, bytes):
        data = obj
    elif isinstance(obj, str):
        data = obj.encode("utf-8")
    else:
        data = canonical_bytes(obj)
    return hashlib.sha256(data).hexdigest()


@dataclass
class Receipt:
    receipt_id: str
    ts: str
    agent_id: str
    protocol_version: str
    mcp_method: str
    tool_name: str
    compartment: str
    tier: int
    decision: str
    execution_hand: str
    args_sha256: str
    result_sha256: str
    human_sig_b64: str | None
    prev_receipt_hash: str
    receipt_hash: str
    server_ed25519_sig_b64: str
    canonical_json: dict[str, Any]

    def to_meta(self) -> dict[str, Any]:
        return {
            "receipt_id": self.receipt_id,
            "ts": self.ts,
            "tier": self.tier,
            "decision": self.decision,
            "execution_hand": self.execution_hand,
            "prev_receipt_hash": self.prev_receipt_hash,
            "receipt_hash": self.receipt_hash,
            "server_ed25519_sig_b64": self.server_ed25519_sig_b64,
            "args_sha256": self.args_sha256,
            "result_sha256": self.result_sha256,
        }


class KeyManager:
    """Manages two isolated Ed25519 keypairs: server receipt key and human approval key."""

    def __init__(
        self,
        server_priv_path: Path,
        server_pub_path: Path,
        human_priv_path: Path,
        human_pub_path: Path,
    ) -> None:
        self.server_priv_path = server_priv_path
        self.server_pub_path = server_pub_path
        self.human_priv_path = human_priv_path
        self.human_pub_path = human_pub_path
        self.server_priv = self._load_or_create(server_priv_path, server_pub_path)
        self.server_pub = self.server_priv.public_key()
        self.human_priv = self._load_or_create(human_priv_path, human_pub_path)
        self.human_pub = self.human_priv.public_key()
        self._used_nonces: set[str] = set()

    @staticmethod
    def _load_or_create(priv_path: Path, pub_path: Path) -> Ed25519PrivateKey:
        priv_path.parent.mkdir(parents=True, exist_ok=True)
        if priv_path.exists():
            key = serialization.load_pem_private_key(priv_path.read_bytes(), password=None)
            if not pub_path.exists():
                pub_path.write_bytes(
                    key.public_key().public_bytes(
                        serialization.Encoding.PEM,
                        serialization.PublicFormat.SubjectPublicKeyInfo,
                    )
                )
            return key
        priv = Ed25519PrivateKey.generate()
        priv_path.write_bytes(
            priv.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            )
        )
        try:
            priv_path.chmod(0o600)
        except OSError:
            pass
        pub_path.write_bytes(
            priv.public_key().public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo,
            )
        )
        return priv

    def server_public_key_b64(self) -> str:
        raw = self.server_pub.public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        )
        return base64.b64encode(raw).decode("ascii")

    def human_public_key_b64(self) -> str:
        raw = self.human_pub.public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        )
        return base64.b64encode(raw).decode("ascii")

    def create_approval_challenge(
        self,
        *,
        agent_id: str,
        tool_name: str,
        args_sha256: str,
        compartment: str,
        ttl_seconds: int = 120,
    ) -> dict[str, Any]:
        return {
            "agent_id": agent_id,
            "tool_name": tool_name,
            "args_sha256": args_sha256,
            "compartment": compartment,
            "nonce": secrets.token_hex(16),
            "expires_epoch": int(time.time()) + ttl_seconds,
        }

    def sign_human_approval(self, challenge: dict[str, Any]) -> dict[str, Any]:
        """Simulates signing a Tier-2 challenge with the human's isolated Ed25519 key."""
        payload = {
            "agent_id": challenge["agent_id"],
            "tool_name": challenge["tool_name"],
            "args_sha256": challenge["args_sha256"],
            "compartment": challenge["compartment"],
            "nonce": challenge["nonce"],
            "expires_epoch": int(challenge["expires_epoch"]),
        }
        sig = self.human_priv.sign(canonical_bytes(payload))
        return {**payload, "signature_b64": base64.b64encode(sig).decode("ascii")}

    def verify_human_approval(
        self,
        approval: dict[str, Any] | None,
        *,
        agent_id: str,
        tool_name: str,
        args_sha256: str,
        compartment: str,
        consume_nonce: bool = True,
    ) -> tuple[bool, str]:
        if not approval or not isinstance(approval, dict):
            return False, "MISSING_HUMAN_SIGNATURE"
        required = ("agent_id", "tool_name", "args_sha256", "compartment", "nonce", "expires_epoch", "signature_b64")
        if any(k not in approval for k in required):
            return False, "MALFORMED_HUMAN_APPROVAL"
        if approval["agent_id"] != agent_id:
            return False, "AGENT_MISMATCH"
        if approval["tool_name"] != tool_name:
            return False, "TOOL_MISMATCH"
        if approval["args_sha256"] != args_sha256:
            return False, "ARGS_HASH_MISMATCH"
        if approval["compartment"] != compartment:
            return False, "COMPARTMENT_MISMATCH"
        if int(approval["expires_epoch"]) < int(time.time()):
            return False, "APPROVAL_EXPIRED"
        nonce = str(approval["nonce"])
        if nonce in self._used_nonces:
            return False, "REPLAYED_NONCE"

        payload = {k: approval[k] for k in ("agent_id", "tool_name", "args_sha256", "compartment", "nonce", "expires_epoch")}
        try:
            sig = base64.b64decode(approval["signature_b64"], validate=True)
            self.human_pub.verify(sig, canonical_bytes(payload))
        except (ValueError, InvalidSignature):
            return False, "INVALID_HUMAN_SIGNATURE"

        if consume_nonce:
            self._used_nonces.add(nonce)
        return True, "VALID_HUMAN_SIGNATURE"

    def issue_receipt(
        self,
        *,
        prev_receipt_hash: str,
        agent_id: str,
        protocol_version: str,
        mcp_method: str,
        tool_name: str,
        compartment: str,
        tier: int,
        decision: str,
        execution_hand: str,
        args_sha256: str,
        result_sha256: str,
        human_sig_b64: str | None = None,
    ) -> Receipt:
        receipt_id = str(uuid.uuid4())
        ts = datetime.now(timezone.utc).isoformat()
        body = {
            "receipt_id": receipt_id,
            "ts": ts,
            "agent_id": agent_id,
            "protocol_version": protocol_version,
            "mcp_method": mcp_method,
            "tool_name": tool_name,
            "compartment": compartment,
            "tier": int(tier),
            "decision": decision,
            "execution_hand": execution_hand,
            "args_sha256": args_sha256,
            "result_sha256": result_sha256,
            "human_sig_b64": human_sig_b64,
            "prev_receipt_hash": prev_receipt_hash or GENESIS_HASH,
        }
        raw = canonical_bytes(body)
        rhash = hashlib.sha256(raw).hexdigest()
        sig_b64 = base64.b64encode(self.server_priv.sign(raw)).decode("ascii")
        return Receipt(
            receipt_id=receipt_id,
            ts=ts,
            agent_id=agent_id,
            protocol_version=protocol_version,
            mcp_method=mcp_method,
            tool_name=tool_name,
            compartment=compartment,
            tier=int(tier),
            decision=decision,
            execution_hand=execution_hand,
            args_sha256=args_sha256,
            result_sha256=result_sha256,
            human_sig_b64=human_sig_b64,
            prev_receipt_hash=prev_receipt_hash or GENESIS_HASH,
            receipt_hash=rhash,
            server_ed25519_sig_b64=sig_b64,
            canonical_json=body,
        )

    @staticmethod
    def verify_receipt_chain(
        server_pub: Ed25519PublicKey,
        receipts: list[dict[str, Any]],
    ) -> tuple[bool, int, str]:
        prev = GENESIS_HASH
        for idx, rec in enumerate(receipts):
            body = rec["canonical_json"] if isinstance(rec["canonical_json"], dict) else json.loads(rec["canonical_json"])
            if body.get("prev_receipt_hash") != prev or rec.get("prev_receipt_hash") != prev:
                return False, idx, f"CHAIN_BREAK_AT_{idx}"
            raw = canonical_bytes(body)
            expected_hash = hashlib.sha256(raw).hexdigest()
            if rec.get("receipt_hash") != expected_hash:
                return False, idx, f"HASH_MISMATCH_AT_{idx}"
            try:
                sig = base64.b64decode(rec["server_ed25519_sig_b64"], validate=True)
                server_pub.verify(sig, raw)
            except (ValueError, InvalidSignature):
                return False, idx, f"SIG_INVALID_AT_{idx}"
            prev = expected_hash
        return True, len(receipts), "OK"
