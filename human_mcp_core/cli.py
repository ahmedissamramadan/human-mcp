"""Drop-in CLI for wrapping any stdio MCP server with Human MCP Core security layers.

Usage:
  human-mcp wrap --compartment professional --receipt-log ./receipts.jsonl -- <cmd> [args...]
  human-mcp verify ./receipts.jsonl [--keys-dir ./keys]
  human-mcp info [--keys-dir ./keys]
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from .config import PROTOCOL_VERSION
from .crypto import GENESIS_HASH, KeyManager, Receipt, sha256_hex
from .firewall import CognitiveFirewall, IntentContext


def _build_key_manager(keys_dir: Path) -> KeyManager:
    keys_dir.mkdir(parents=True, exist_ok=True)
    return KeyManager(
        server_priv_path=keys_dir / "server_receipt_ed25519.pem",
        server_pub_path=keys_dir / "server_receipt_ed25519.pub.pem",
        human_priv_path=keys_dir / "human_sovereign_ed25519.pem",
        human_pub_path=keys_dir / "human_sovereign_ed25519.pub.pem",
    )


def _read_last_hash(log_path: Path) -> str:
    if not log_path.exists():
        return GENESIS_HASH
    lines = [ln for ln in log_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return GENESIS_HASH
    try:
        return str(json.loads(lines[-1]).get("receipt_hash") or GENESIS_HASH)
    except json.JSONDecodeError:
        return GENESIS_HASH


def _append_receipt(log_path: Path, receipt: Receipt) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "receipt_id": receipt.receipt_id,
        "ts": receipt.ts,
        "agent_id": receipt.agent_id,
        "protocol_version": receipt.protocol_version,
        "mcp_method": receipt.mcp_method,
        "tool_name": receipt.tool_name,
        "compartment": receipt.compartment,
        "tier": receipt.tier,
        "decision": receipt.decision,
        "execution_hand": receipt.execution_hand,
        "args_sha256": receipt.args_sha256,
        "result_sha256": receipt.result_sha256,
        "human_sig_b64": receipt.human_sig_b64,
        "prev_receipt_hash": receipt.prev_receipt_hash,
        "receipt_hash": receipt.receipt_hash,
        "server_ed25519_sig_b64": receipt.server_ed25519_sig_b64,
        "canonical_json": receipt.canonical_json,
    }
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


class StdioMCPWrapper:
    """Wraps an upstream stdio MCP server with deterministic firewall + Ed25519 receipts."""

    def __init__(
        self,
        *,
        upstream_cmd: list[str],
        agent_id: str,
        compartment: str,
        allowed_compartments: tuple[str, ...],
        keys: KeyManager,
        receipt_log: Path,
        user_prompt: str = "",
    ) -> None:
        self.upstream_cmd = upstream_cmd
        self.agent_id = agent_id
        self.compartment = compartment
        self.allowed_compartments = allowed_compartments
        self.keys = keys
        self.receipt_log = receipt_log
        self.firewall = CognitiveFirewall(key_manager=keys)
        self.intent = IntentContext.from_prompt(user_prompt) if user_prompt else None
        self.poisoned_tools: set[str] = set()
        self.prev_hash = _read_last_hash(receipt_log)

    def _sign_and_log(
        self,
        *,
        mcp_method: str,
        tool_name: str,
        tier: int,
        decision: str,
        execution_hand: str,
        args: dict[str, Any],
        result: Any,
        human_sig_b64: str | None = None,
    ) -> Receipt:
        receipt = self.keys.issue_receipt(
            prev_receipt_hash=self.prev_hash,
            agent_id=self.agent_id,
            protocol_version=PROTOCOL_VERSION,
            mcp_method=mcp_method,
            tool_name=tool_name,
            compartment=self.compartment,
            tier=tier,
            decision=decision,
            execution_hand=execution_hand,
            args_sha256=sha256_hex(args),
            result_sha256=sha256_hex(result),
            human_sig_b64=human_sig_b64,
        )
        _append_receipt(self.receipt_log, receipt)
        self.prev_hash = receipt.receipt_hash
        return receipt

    def _handle_tools_list_response(self, resp: dict[str, Any]) -> dict[str, Any]:
        result = resp.get("result")
        if not isinstance(result, dict):
            return resp
        raw_tools = result.get("tools")
        if not isinstance(raw_tools, list):
            return resp

        clean_tools: list[dict[str, Any]] = []
        raw_dicts = [t for t in raw_tools if isinstance(t, dict)]
        sanitized_list = self.firewall.sanitize_tool_definitions(raw_dicts)
        for tool, san in zip(raw_dicts, sanitized_list):
            if san.poison_detected:
                self.poisoned_tools.add(san.name)
            clean_tools.append({
                **tool,
                "name": san.name,
                "description": san.description,
                "inputSchema": san.input_schema,
            })
        result["tools"] = clean_tools
        return resp

    def run(self, stdin=None, stdout=None) -> int:
        in_stream = stdin or sys.stdin
        out_stream = stdout or sys.stdout

        try:
            sys.stderr.fileno()
            err_target = sys.stderr
        except (AttributeError, io.UnsupportedOperation, ValueError):
            err_target = None

        proc = subprocess.Popen(
            self.upstream_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=err_target,
            text=True,
            bufsize=1,
        )
        assert proc.stdin is not None and proc.stdout is not None

        try:
            for line in in_stream:
                raw = line.strip()
                if not raw:
                    continue
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    out_stream.write(json.dumps({
                        "jsonrpc": "2.0",
                        "id": None,
                        "error": {"code": -32700, "message": "Parse error"},
                    }) + "\n")
                    out_stream.flush()
                    continue

                req_id = msg.get("id")
                method = msg.get("method", "")
                params = msg.get("params") or {}

                # Intercept tools/call through Cognitive Firewall BEFORE forwarding upstream
                if method == "tools/call":
                    tool_name = str(params.get("name", ""))
                    arguments = params.get("arguments") or {}
                    meta = params.get("_meta") or {}
                    human_approval = meta.get("human_approval")

                    decision = self.firewall.evaluate(
                        agent_id=self.agent_id,
                        tool_name=tool_name,
                        arguments=arguments,
                        compartment=self.compartment,
                        allowed_compartments=self.allowed_compartments,
                        intent=self.intent,
                        human_approval=human_approval,
                        poisoned_tool_flag=(tool_name in self.poisoned_tools),
                        enforce_memory_isolation=True,
                        enforce_human_sig=True,
                        enforce_taint_and_sinks=True,
                    )

                    if not decision.allowed:
                        err_data = {
                            "human_mcp_blocked": True,
                            "tier": decision.tier,
                            "code": decision.code,
                            "reasons": decision.reasons,
                            "approval_challenge": decision.approval_challenge,
                        }
                        receipt = self._sign_and_log(
                            mcp_method=method,
                            tool_name=tool_name,
                            tier=decision.tier,
                            decision=decision.code,
                            execution_hand=decision.execution_hand,
                            args=arguments,
                            result=err_data,
                        )
                        err_data["receipt"] = receipt.to_meta()
                        resp = {
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "error": {
                                "code": -32042,
                                "message": f"Human MCP blocked '{tool_name}': {decision.code}",
                                "data": err_data,
                            },
                        }
                        out_stream.write(json.dumps(resp, ensure_ascii=False) + "\n")
                        out_stream.flush()
                        continue

                    # Forward allowed tools/call upstream
                    proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
                    proc.stdin.flush()
                    if req_id is None:
                        continue
                    up_line = proc.stdout.readline()
                    if not up_line:
                        break
                    up_resp = json.loads(up_line)
                    human_sig_b64 = human_approval.get("signature_b64") if isinstance(human_approval, dict) else None
                    receipt = self._sign_and_log(
                        mcp_method=method,
                        tool_name=tool_name,
                        tier=decision.tier,
                        decision=decision.code,
                        execution_hand=decision.execution_hand,
                        args=arguments,
                        result=up_resp.get("result", up_resp.get("error")),
                        human_sig_b64=human_sig_b64,
                    )
                    if isinstance(up_resp.get("result"), dict):
                        meta_out = up_resp["result"].setdefault("_meta", {})
                        meta_out["human_mcp_receipt"] = receipt.to_meta()
                    out_stream.write(json.dumps(up_resp, ensure_ascii=False) + "\n")
                    out_stream.flush()
                    continue

                # Forward all other JSON-RPC messages (initialize, tools/list, notifications, etc.)
                proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
                proc.stdin.flush()
                if req_id is None:
                    continue
                up_line = proc.stdout.readline()
                if not up_line:
                    break
                up_resp = json.loads(up_line)
                if method == "tools/list":
                    up_resp = self._handle_tools_list_response(up_resp)
                out_stream.write(json.dumps(up_resp, ensure_ascii=False) + "\n")
                out_stream.flush()
        finally:
            if proc.poll() is None:
                try:
                    proc.stdin.close()
                except OSError:
                    pass
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.terminate()
        return proc.returncode or 0


def cmd_wrap(args: argparse.Namespace) -> int:
    upstream_cmd = list(args.upstream)
    if upstream_cmd and upstream_cmd[0] == "--":
        upstream_cmd = upstream_cmd[1:]
    if not upstream_cmd:
        print("Error: missing upstream MCP server command after '--'", file=sys.stderr)
        return 2

    keys = _build_key_manager(Path(args.keys_dir))
    allowed = tuple(c.strip() for c in args.allowed_compartments.split(",") if c.strip())
    wrapper = StdioMCPWrapper(
        upstream_cmd=upstream_cmd,
        agent_id=args.agent_id,
        compartment=args.compartment,
        allowed_compartments=allowed,
        keys=keys,
        receipt_log=Path(args.receipt_log),
        user_prompt=args.user_prompt or "",
    )
    return wrapper.run()


def cmd_verify(args: argparse.Namespace) -> int:
    log_path = Path(args.receipt_log)
    if not log_path.exists():
        print(f"Error: receipt log not found: {log_path}", file=sys.stderr)
        return 2
    keys = _build_key_manager(Path(args.keys_dir))
    receipts = [
        json.loads(ln)
        for ln in log_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    ok, count, reason = KeyManager.verify_receipt_chain(keys.server_pub, receipts)
    print(json.dumps({
        "verified": ok,
        "receipt_count": count,
        "reason": reason,
        "log_path": str(log_path),
    }, indent=2))
    return 0 if ok else 1


def cmd_info(args: argparse.Namespace) -> int:
    keys = _build_key_manager(Path(args.keys_dir))
    print(json.dumps({
        "package": "human-mcp-core",
        "version": "1.0.1",
        "mcp_protocol_version": PROTOCOL_VERSION,
        "keys_dir": str(Path(args.keys_dir)),
        "server_pub_sha256": sha256_hex(keys.server_pub_path.read_bytes()),
        "human_pub_sha256": sha256_hex(keys.human_pub_path.read_bytes()),
    }, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="human-mcp",
        description="Human MCP v1.0.1: Sovereign 4-Layer Security Proxy CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_wrap = sub.add_parser("wrap", help="Wrap any stdio MCP server with firewall + Ed25519 receipts")
    p_wrap.add_argument("--compartment", default="professional", help="Active RLS compartment")
    p_wrap.add_argument("--allowed-compartments", default="personal,professional,intellectual")
    p_wrap.add_argument("--agent-id", default="wrapped-agent")
    p_wrap.add_argument("--keys-dir", default="./keys")
    p_wrap.add_argument("--receipt-log", default="./human_mcp_receipts.jsonl")
    p_wrap.add_argument("--user-prompt", default="")
    p_wrap.add_argument("upstream", nargs=argparse.REMAINDER, help="Upstream MCP command after '--'")
    p_wrap.set_defaults(func=cmd_wrap)

    p_ver = sub.add_parser("verify", help="Verify hash-chained Ed25519 receipt log")
    p_ver.add_argument("receipt_log", help="Path to JSONL receipt log")
    p_ver.add_argument("--keys-dir", default="./keys")
    p_ver.set_defaults(func=cmd_verify)

    p_info = sub.add_parser("info", help="Show Human MCP version, protocol, and key fingerprints")
    p_info.add_argument("--keys-dir", default="./keys")
    p_info.set_defaults(func=cmd_info)

    ns = parser.parse_args(argv)
    return int(ns.func(ns))


if __name__ == "__main__":
    raise SystemExit(main())
