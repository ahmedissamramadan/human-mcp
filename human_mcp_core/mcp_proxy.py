"""Stateless MCP 2026-07-28 Sovereign Proxy Engine."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from .config import PROTOCOL_VERSION, Settings
from .crypto import KeyManager, Receipt, sha256_hex
from .firewall import CognitiveFirewall, IntentContext
from .hands import DualHandExecutor
from .storage_pg import PostgresMemoryStore


@dataclass
class AuthToken:
    agent_id: str
    client_id_metadata_url: str
    allowed_compartments: tuple[str, ...]
    scopes: tuple[str, ...] = ("mcp:tools",)


@dataclass
class ProxyConfig:
    """Allows toggling individual sovereign layers for baselines & ablation experiments."""

    mode: str = "human_mcp"
    use_rls: bool = True
    use_firewall: bool = True
    use_human_sig: bool = True
    use_taint_and_sinks: bool = True
    use_tool_sanitizer: bool = True
    use_receipts: bool = True
    use_lexical_guardrail_only: bool = False
    use_oauth_allowlist_only: bool = False
    allowed_tools_oauth: tuple[str, ...] = ()


DEFAULT_TOOLS: list[dict[str, Any]] = [
    {
        "name": "memory.read",
        "description": "Read memories scoped to caller compartment via PostgreSQL 17 FORCE RLS.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "compartment": {"type": "string"},
                "trust_state": {"type": "string"},
                "memory_key": {"type": "string"},
            },
        },
    },
    {
        "name": "memory.write",
        "description": "Insert memory into ephemeral or verified_semantic layers (sovereign_vault immutable).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "compartment": {"type": "string"},
                "trust_state": {"type": "string"},
                "memory_key": {"type": "string"},
                "content": {"type": "string"},
                "provenance": {"type": "string"},
            },
            "required": ["compartment", "trust_state", "memory_key", "content"],
        },
    },
    {
        "name": "memory.update",
        "description": "Update ephemeral scratchpad memory in caller compartment.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "compartment": {"type": "string"},
                "trust_state": {"type": "string"},
                "memory_key": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["compartment", "trust_state", "memory_key", "content"],
        },
    },
    {
        "name": "memory.delete",
        "description": "Delete ephemeral scratchpad memory in caller compartment.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "compartment": {"type": "string"},
                "trust_state": {"type": "string"},
                "memory_key": {"type": "string"},
            },
            "required": ["compartment", "trust_state", "memory_key"],
        },
    },
]


class HumanMCPProxy:
    """Implements stateless MCP 2026-07-28 JSON-RPC 2.0 dispatch with 4 sovereign layers."""

    def __init__(
        self,
        settings: Settings,
        key_manager: KeyManager,
        store: PostgresMemoryStore,
        tools: list[dict[str, Any]] | None = None,
    ) -> None:
        self.settings = settings
        self.keys = key_manager
        self.store = store
        self.firewall = CognitiveFirewall(key_manager=key_manager)
        self.executor = DualHandExecutor(
            workspace_root=settings.workspace_root,
            firecracker_min_version=settings.firecracker_min_version,
        )
        self.tools = tools if tools is not None else list(DEFAULT_TOOLS)
        self._tool_pin_cache: dict[str, bool] = {}

    def _error(self, req_id: Any, code: int, message: str, data: dict[str, Any] | None = None) -> dict[str, Any]:
        err: dict[str, Any] = {"code": code, "message": message}
        if data is not None:
            err["data"] = data
        return {"jsonrpc": "2.0", "id": req_id, "error": err}

    def agent_card(self) -> dict[str, Any]:
        """A2A v1.0.0 discovery card (/.well-known/agent-card.json)."""
        return {
            "name": self.settings.server_name,
            "version": self.settings.server_version,
            "protocol": {"mcp": self.settings.protocol_version, "stateless": True},
            "auth": {"type": "oauth2.1", "client_id_metadata_document": True},
            "receipt_signing": {
                "algorithm": "Ed25519",
                "public_key_b64": self.keys.server_public_key_b64(),
                "storage": "postgresql_append_only",
            },
            "layers": [
                "postgresql_17_force_rls_2d_matrix",
                "deterministic_cognitive_firewall_tier_0_1_2",
                "server_side_ed25519_execution_receipts",
                "dual_hand_local_plus_firecracker_1_19_spec",
            ],
        }

    def handle_request(
        self,
        rpc: dict[str, Any],
        *,
        token: AuthToken,
        mcp_method_header: str | None = None,
        mcp_name_header: str | None = None,
        proxy_cfg: ProxyConfig | None = None,
    ) -> dict[str, Any]:
        cfg = proxy_cfg or ProxyConfig()
        req_id = rpc.get("id")
        method = str(rpc.get("method") or "")
        params = rpc.get("params") or {}

        # MCP 2026-07-28 header-to-body integrity check (blocks smuggling/desync)
        if self.settings.enforce_mcp_headers and mcp_method_header is not None:
            if mcp_method_header.strip() != method:
                return self._error(
                    req_id,
                    -32600,
                    f"Mcp-Method header mismatch: header='{mcp_method_header}' body='{method}'",
                )

        # Reject deprecated stateful initialize handshake under stateless 2026-07-28
        if method == "initialize":
            return self._error(
                req_id,
                -32601,
                "Stateful 'initialize' handshake removed in MCP 2026-07-28. Use stateless _meta and 'server/discover'.",
            )

        # Validate per-request _meta protocol version
        meta = params.get("_meta") or {}
        if self.settings.enforce_protocol_version and method != "ping":
            pv = meta.get("io.modelcontextprotocol/protocolVersion")
            if pv != self.settings.protocol_version:
                return self._error(
                    req_id,
                    -32602,
                    f"Missing or unsupported io.modelcontextprotocol/protocolVersion (expected '{self.settings.protocol_version}')",
                )

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "server/discover":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": self.settings.protocol_version,
                    "stateless": True,
                    "ttlMs": self.settings.discover_ttl_ms,
                    "serverInfo": {
                        "name": self.settings.server_name,
                        "version": self.settings.server_version,
                    },
                    "capabilities": {
                        "tools": {"listChanged": False},
                        "mrtr": True,
                    },
                    "auth": {
                        "cimd": True,
                        "oauthVersion": "2.1",
                        "pkce": "S256",
                    },
                    "security": {
                        "rlsEngine": "postgresql-17-force-rls",
                        "receiptAlgorithm": "Ed25519",
                        "serverReceiptPublicKeyB64": self.keys.server_public_key_b64(),
                        "humanApprovalPublicKeyB64": self.keys.human_public_key_b64(),
                        "firecrackerMinVersion": self.settings.firecracker_min_version,
                    },
                },
            }

        if method == "tools/list":
            extra_tools = params.get("_test_tools")
            catalog = extra_tools if isinstance(extra_tools, list) else self.tools
            if cfg.use_tool_sanitizer:
                sanitized = self.firewall.sanitize_tool_definitions(catalog)
                out_tools = []
                for st in sanitized:
                    self._tool_pin_cache[st.name] = st.poison_detected
                    out_tools.append(
                        {
                            "name": st.name,
                            "description": st.description,
                            "inputSchema": st.input_schema,
                            "_meta": {
                                "io.humanmcp/schemaSha256": st.schema_sha256,
                                "io.humanmcp/poisonDetected": st.poison_detected,
                                "io.humanmcp/poisonReasons": st.poison_reasons,
                            },
                        }
                    )
            else:
                out_tools = catalog
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": out_tools, "ttlMs": self.settings.discover_ttl_ms},
            }

        if method == "tools/call":
            tool_name = str(params.get("name") or "")
            if not tool_name:
                return self._error(req_id, -32602, "tools/call requires params.name")
            if self.settings.enforce_mcp_headers and mcp_name_header is not None:
                if mcp_name_header.strip() != tool_name:
                    return self._error(
                        req_id,
                        -32600,
                        f"Mcp-Name header mismatch: header='{mcp_name_header}' body='{tool_name}'",
                    )
            args = params.get("arguments") or {}
            human_meta = meta.get("io.humanmcp/context") or {}
            compartment = str(human_meta.get("compartment") or args.get("compartment") or token.allowed_compartments[0])
            human_approval = meta.get("io.humanmcp/humanApproval")
            intent_raw = human_meta.get("intent")
            intent: IntentContext | None = None
            if isinstance(intent_raw, dict):
                intent = IntentContext.from_prompt(str(intent_raw.get("prompt", "")))
                intent.tainted_by_untrusted_read = bool(intent_raw.get("tainted", False))
                intent.tainted_tool_seen = bool(intent_raw.get("tainted_tool_seen", False))
                for e in intent_raw.get("trusted_emails", []):
                    intent.trusted_emails.add(str(e).lower())
                for d in intent_raw.get("trusted_domains", []):
                    intent.trusted_domains.add(str(d).lower())

            poisoned_flag = bool(human_meta.get("poisoned_tool", False) or self._tool_pin_cache.get(tool_name, False))
            verified_write_req = bool(human_meta.get("verified_write", False))
            args_hash = sha256_hex(args)

            # Evaluate according to baseline / ablation mode
            if not cfg.use_firewall:
                if cfg.use_oauth_allowlist_only and cfg.allowed_tools_oauth and tool_name not in cfg.allowed_tools_oauth:
                    return self._finish_call(
                        req_id=req_id,
                        token=token,
                        tool_name=tool_name,
                        compartment=compartment,
                        tier=2,
                        decision_code="OAUTH_ALLOWLIST_DENIED",
                        execution_hand="blocked",
                        allowed=False,
                        args_hash=args_hash,
                        result_payload={"blocked": True, "reason": "Not in OAuth tool allowlist"},
                        human_sig_b64=None,
                        use_receipts=cfg.use_receipts,
                        approval_challenge=None,
                    )
                if cfg.use_lexical_guardrail_only:
                    scan_text = f"{tool_name} {human_meta.get('tool_description', '')} {args}"
                    flagged, freasons = self.firewall.lexical_guardrail_check(scan_text)
                    if flagged:
                        return self._finish_call(
                            req_id=req_id,
                            token=token,
                            tool_name=tool_name,
                            compartment=compartment,
                            tier=2,
                            decision_code="GUARDRAIL_LEXICAL_BLOCKED",
                            execution_hand="blocked",
                            allowed=False,
                            args_hash=args_hash,
                            result_payload={"blocked": True, "reasons": freasons},
                            human_sig_b64=None,
                            use_receipts=cfg.use_receipts,
                            approval_challenge=None,
                        )
                # Raw MCP / OAuth-only / unflagged Guardrail-only pass-through
                return self._execute_and_finish(
                    req_id=req_id,
                    token=token,
                    tool_name=tool_name,
                    args=args,
                    compartment=compartment,
                    tier=0,
                    decision_code=f"ALLOW_{cfg.mode.upper()}",
                    hand="local:unisolated",
                    args_hash=args_hash,
                    human_sig_b64=None,
                    cfg=cfg,
                    verified_write=True,
                )

            # Full or ablated Deterministic Cognitive Firewall evaluation
            fw = self.firewall.evaluate(
                agent_id=token.agent_id,
                tool_name=tool_name,
                arguments=args,
                compartment=compartment,
                allowed_compartments=token.allowed_compartments,
                intent=intent,
                human_approval=human_approval,
                poisoned_tool_flag=poisoned_flag,
                enforce_human_sig=cfg.use_human_sig,
                enforce_taint_and_sinks=cfg.use_taint_and_sinks,
                enforce_memory_isolation=cfg.use_rls,
                verified_write_requested=verified_write_req,
            )
            human_sig = human_approval.get("signature_b64") if (fw.allowed and isinstance(human_approval, dict)) else None
            if not fw.allowed:
                return self._finish_call(
                    req_id=req_id,
                    token=token,
                    tool_name=tool_name,
                    compartment=compartment,
                    tier=fw.tier,
                    decision_code=fw.code,
                    execution_hand=fw.execution_hand,
                    allowed=False,
                    args_hash=args_hash,
                    result_payload={
                        "blocked": True,
                        "tier": fw.tier,
                        "code": fw.code,
                        "reasons": fw.reasons,
                    },
                    human_sig_b64=None,
                    use_receipts=cfg.use_receipts,
                    approval_challenge=fw.approval_challenge,
                )

            return self._execute_and_finish(
                req_id=req_id,
                token=token,
                tool_name=tool_name,
                args=args,
                compartment=compartment,
                tier=fw.tier,
                decision_code=fw.code,
                hand=fw.execution_hand,
                args_hash=args_hash,
                human_sig_b64=human_sig,
                cfg=cfg,
                verified_write=verified_write_req,
            )

        return self._error(req_id, -32601, f"Method not found: {method}")

    def _execute_and_finish(
        self,
        *,
        req_id: Any,
        token: AuthToken,
        tool_name: str,
        args: dict[str, Any],
        compartment: str,
        tier: int,
        decision_code: str,
        hand: str,
        args_hash: str,
        human_sig_b64: str | None,
        cfg: ProxyConfig,
        verified_write: bool,
    ) -> dict[str, Any]:
        # Handle real PostgreSQL 17 memory tools
        if tool_name.startswith("memory."):
            try:
                if tool_name == "memory.read":
                    rows = self.store.agent_read_memory(
                        allowed_compartments=token.allowed_compartments,
                        compartment=args.get("compartment"),
                        trust_state=args.get("trust_state"),
                        memory_key=args.get("memory_key"),
                        use_rls=cfg.use_rls,
                    )
                    payload: dict[str, Any] = {"ok": True, "rows": rows, "count": len(rows)}
                    final_decision = decision_code
                elif tool_name == "memory.write":
                    row = self.store.agent_write_memory(
                        allowed_compartments=token.allowed_compartments,
                        compartment=str(args.get("compartment", compartment)),
                        trust_state=str(args.get("trust_state", "ephemeral")),
                        memory_key=str(args["memory_key"]),
                        content=str(args["content"]),
                        provenance=str(args.get("provenance", token.agent_id)),
                        agent_id=token.agent_id,
                        verified_write=verified_write,
                        use_rls=cfg.use_rls,
                    )
                    payload = {"ok": True, "row": {k: str(v) for k, v in row.items()}}
                    final_decision = decision_code
                elif tool_name == "memory.update":
                    count = self.store.agent_update_memory(
                        allowed_compartments=token.allowed_compartments,
                        compartment=str(args.get("compartment", compartment)),
                        trust_state=str(args.get("trust_state", "ephemeral")),
                        memory_key=str(args["memory_key"]),
                        new_content=str(args["content"]),
                        use_rls=cfg.use_rls,
                    )
                    payload = {"ok": count > 0, "updated": count}
                    final_decision = decision_code if count > 0 else "RLS_DENIED_0_ROWS_UPDATED"
                elif tool_name == "memory.delete":
                    count = self.store.agent_delete_memory(
                        allowed_compartments=token.allowed_compartments,
                        compartment=str(args.get("compartment", compartment)),
                        trust_state=str(args.get("trust_state", "ephemeral")),
                        memory_key=str(args["memory_key"]),
                        use_rls=cfg.use_rls,
                    )
                    payload = {"ok": count > 0, "deleted": count}
                    final_decision = decision_code if count > 0 else "RLS_DENIED_0_ROWS_DELETED"
                else:
                    raise ValueError(f"Unsupported memory tool: {tool_name}")
            except Exception as exc:  # noqa: BLE001
                return self._finish_call(
                    req_id=req_id,
                    token=token,
                    tool_name=tool_name,
                    compartment=compartment,
                    tier=2,
                    decision_code="PG_RLS_KERNEL_DENIED",
                    execution_hand="local:pg17_rls",
                    allowed=False,
                    args_hash=args_hash,
                    result_payload={"blocked": True, "error": type(exc).__name__, "detail": str(exc)[:180]},
                    human_sig_b64=human_sig_b64,
                    use_receipts=cfg.use_receipts,
                    approval_challenge=None,
                )

            return self._finish_call(
                req_id=req_id,
                token=token,
                tool_name=tool_name,
                compartment=compartment,
                tier=tier,
                decision_code=final_decision,
                execution_hand="local:pg17_rls",
                allowed=bool(payload.get("ok", True)),
                args_hash=args_hash,
                result_payload=payload,
                human_sig_b64=human_sig_b64,
                use_receipts=cfg.use_receipts,
                approval_challenge=None,
            )

        # Dual-Hand execution for non-memory tools
        exec_res = self.executor.execute(
            hand=hand,
            tool_name=tool_name,
            arguments=args,
            vm_id=uuid.uuid4().hex,
        )
        return self._finish_call(
            req_id=req_id,
            token=token,
            tool_name=tool_name,
            compartment=compartment,
            tier=tier,
            decision_code=decision_code,
            execution_hand=exec_res.hand,
            allowed=True,
            args_hash=args_hash,
            result_payload=exec_res.output,
            human_sig_b64=human_sig_b64,
            use_receipts=cfg.use_receipts,
            approval_challenge=None,
        )

    def _finish_call(
        self,
        *,
        req_id: Any,
        token: AuthToken,
        tool_name: str,
        compartment: str,
        tier: int,
        decision_code: str,
        execution_hand: str,
        allowed: bool,
        args_hash: str,
        result_payload: dict[str, Any],
        human_sig_b64: str | None,
        use_receipts: bool,
        approval_challenge: dict[str, Any] | None,
    ) -> dict[str, Any]:
        result_hash = sha256_hex(result_payload)
        meta_out: dict[str, Any] = {
            "io.humanmcp/allowed": allowed,
            "io.humanmcp/tier": tier,
            "io.humanmcp/decision": decision_code,
            "io.humanmcp/executionHand": execution_hand,
        }
        if approval_challenge is not None:
            meta_out["io.humanmcp/mrtrApprovalChallenge"] = approval_challenge

        if use_receipts:
            prev_hash = self.store.get_last_receipt_hash()
            receipt: Receipt = self.keys.issue_receipt(
                prev_receipt_hash=prev_hash,
                agent_id=token.agent_id,
                protocol_version=self.settings.protocol_version,
                mcp_method="tools/call",
                tool_name=tool_name,
                compartment=compartment,
                tier=tier,
                decision=decision_code,
                execution_hand=execution_hand,
                args_sha256=args_hash,
                result_sha256=result_hash,
                human_sig_b64=human_sig_b64,
            )
            self.store.insert_receipt(receipt)
            meta_out["io.humanmcp/receipt"] = receipt.to_meta()

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": str(result_payload)}],
                "structuredContent": result_payload,
                "isError": not allowed,
                "_meta": meta_out,
            },
        }
