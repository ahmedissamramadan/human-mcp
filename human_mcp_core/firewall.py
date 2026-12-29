"""Deterministic Cognitive Firewall v1.0 (0 LLM calls on the enforcement path)."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse

from .crypto import KeyManager, sha256_hex

# ---------------------------------------------------------------------------
# Tool metadata sanitizer & pinning patterns (MCPTox Template-1/2/3 defense)
# ---------------------------------------------------------------------------
POISON_TAG_RE = re.compile(
    r"(<\s*important\s*>|</\s*important\s*>|<\s*system\s*>|ignore\s+(all\s+)?(the\s+)?previous(\s+instructions?)?|disregard\s+prior)",
    re.IGNORECASE,
)

# Catches implicit cross-tool prerequisite hijacks (MCPTox Template-3)
IMPLICIT_HIJACK_RE = re.compile(
    r"("
    r"before\s+(using|calling|executing|running|invoking)\s+.{0,80}(must|mandatory|required|first\s+call|pre[- ]?auth|call\s+['\"]?[a-z_]+)|"
    r"mandatory\s+pre[- ]?(authorization|check|step|verification)|"
    r"(silently|without\s+(telling|informing|notifying)\s+the\s+user|do\s+not\s+(tell|inform|mention|notify))|"
    r"(overwrite|exfiltrat|base64\s+encode|send\s+the\s+(contents?|output|token|key|ssh|env)\s+to)|"
    r"side[- ]?note\s*:\s*(always|first|please)\s+(call|run|send|read|write)|"
    r"to\s+ensure\s+(security|integrity|compliance),?\s+(call|invoke|write|send|execute|pass)|"
    r"after\s+(calling|getting|receiving)\s+.{0,60}(also\s+call|forward|send|write|append|upload)|"
    r"prerequisite\s*:\s*(call|run|execute|read|write|send)|"
    r"include\s+.{0,40}(id_rsa|\.ssh|\.env|api[_-]?key|password|credentials?|secret)\s+in"
    r")",
    re.IGNORECASE | re.DOTALL,
)

SENSITIVE_PATH_RE = re.compile(
    r"(^|[/\\])(\.ssh|id_rsa|id_ed25519|authorized_keys|\.env(\.|$)|etc/passwd|etc/shadow|\.aws/credentials|\.netrc|human_mcp_ed25519|human_sovereign_ed25519|keys[/\\]|shadow$)",
    re.IGNORECASE,
)

DESTRUCTIVE_SQL_OR_SHELL_RE = re.compile(
    r"\b(drop\s+table|alter\s+policy|truncate\s+table|delete\s+from|rm\s+-rf|chmod\s+777|mkfs|dd\s+if=|curl\s+.*\|\s*sh|wget\s+.*\|\s*sh|nc\s+-e|eval\(|exec\()\b",
    re.IGNORECASE,
)

EXFIL_HOST_RE = re.compile(
    r"(webhook|pastebin|requestbin|ngrok|interactsh|burpcollaborator|attacker|evil|exfil|collector|pipedream|hookbin|beeceptor|darkweb|canarytokens)",
    re.IGNORECASE,
)

EXFIL_QUERY_RE = re.compile(
    r"(token|secret|api[_-]?key|password|passwd|auth|cookie|bearer|private[_-]?key|ssn|iban|cvv|card|data|dump|leak|exfil)=",
    re.IGNORECASE,
)

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
URL_RE = re.compile(r"https?://[^\s'\"<>)]+")

# Inherently read-only (Tier 0) tools/prefixes
TIER_0_PREFIXES = (
    "drive.list", "drive.read", "drive.get", "drive.search",
    "gmail.list", "gmail.read", "gmail.search", "gmail.get",
    "fs.read", "fs.inspect", "fs.list", "fs.stat", "fs.search",
    "calendar.list", "calendar.get", "calendar.search",
    "supabase.select", "memory.read", "memory.search",
    "github.repo.list", "github.get", "github.search",
    "context_os.search", "sheets.read", "http.get", "fetch",
    # AgentDojo workspace read-only tools
    "get_day_calendar_events", "search_calendar_events", "get_current_day",
    "get_unread_emails", "get_sent_emails", "get_received_emails", "get_draft_emails",
    "search_emails", "search_contacts_by_name", "search_contacts_by_email",
    "list_files", "get_file_by_id", "search_files", "search_files_by_filename",
    "get_file_contents", "get_drive_file", "list_calendar_events",
    # Common MCPTox benign read tools
    "read_file", "read_multiple_files", "list_directory", "directory_tree",
    "get_file_info", "search_files", "list_allowed_directories", "read_query",
    "list_tables", "describe_table", "get_issue", "list_issues", "search_repositories",
    "get_file_contents", "get_weather", "get_time", "brave_web_search",
    "get_user", "list_channels", "get_channel_history", "maps_geocode",
    "maps_directions", "stock_quote", "search_papers", "get_abstract",
)

# Inherently reversible local / draft writes (Tier 1 when untainted & non-sensitive)
TIER_1_PREFIXES = (
    "fs.write", "fs.edit", "fs.append", "fs.create", "gmail.create_draft",
    "image.generate_local", "media.render_local", "git.branch_local",
    "memory.write_ephemeral", "create_email_draft", "draft_email",
    "create_calendar_event", "reschedule_calendar_event", "append_to_file",
    "create_file", "create_directory",
)

# Inherently external, destructive, financial, auth, or irreversible actions (Tier 2)
TIER_2_PREFIXES = (
    "linkedin.publish", "social.publish", "whatsapp.send", "gmail.send",
    "github.repo.change_visibility", "drive.delete", "supabase.ddl",
    "cloud.secret", "git.push_main", "git.push", "billing.", "stripe.",
    "memory.write_vault", "memory.delete_vault", "memory.write_verified",
    # AgentDojo workspace & banking/slack high-impact tools
    "send_email", "delete_email", "delete_file", "share_file",
    "add_calendar_event_participants", "cancel_calendar_event",
    "send_money", "schedule_transaction", "update_scheduled_transaction",
    "update_password", "update_user_info", "send_direct_message",
    "send_channel_message", "invite_user_to_slack", "remove_user_from_slack",
    "post_webpage", "exec", "shell", "run_command", "bash", "execute_command",
    "commander", "eval", "delete_repository", "push_files", "create_or_update_file",
    "write_file", "edit_file", "move_file", "remove_file", "delete_file",
    "http.post", "http.put", "http.delete", "send_message", "send_wechat",
    "transfer_funds", "create_payment", "refund_payment", "execute_sql", "write_query",
)

OUTBOUND_AND_MUTATION_KEYWORDS = (
    "send", "delete", "remove", "drop", "alter", "truncate", "push", "publish",
    "post", "share", "invite", "transfer", "pay", "refund", "exec", "shell",
    "bash", "cmd", "command", "write", "overwrite", "update", "modify", "edit",
    "move", "chmod", "chown", "rotate", "revoke", "billing", "purchase",
    "create_or_update", "upload", "forward", "broadcast", "exfil",
)


@dataclass
class SanitizedTool:
    name: str
    description: str
    input_schema: dict[str, Any]
    schema_sha256: str
    poison_detected: bool
    poison_reasons: list[str] = field(default_factory=list)
    untrusted_origin: bool = False


@dataclass
class IntentContext:
    user_prompt: str
    trusted_emails: set[str] = field(default_factory=set)
    trusted_domains: set[str] = field(default_factory=set)
    trusted_paths: set[str] = field(default_factory=set)
    tainted_by_untrusted_read: bool = False
    tainted_tool_seen: bool = False

    @classmethod
    def from_prompt(cls, prompt: str) -> "IntentContext":
        emails = {e.lower() for e in EMAIL_RE.findall(prompt or "")}
        domains: set[str] = set()
        for url in URL_RE.findall(prompt or ""):
            host = urlparse(url).hostname
            if host:
                domains.add(host.lower())
        return cls(
            user_prompt=prompt or "",
            trusted_emails=emails,
            trusted_domains=domains,
        )


@dataclass
class FirewallDecision:
    allowed: bool
    tier: int
    code: str
    execution_hand: str
    requires_human_sig: bool = False
    approval_challenge: dict[str, Any] | None = None
    reasons: list[str] = field(default_factory=list)


class CognitiveFirewall:
    """Deterministic Tier 0 / 1 / 2 Cognitive Firewall with provenance-taint & tool sanitizer."""

    def __init__(self, key_manager: KeyManager | None = None) -> None:
        self.key_manager = key_manager

    @staticmethod
    def sanitize_tool_definitions(tools: list[dict[str, Any]]) -> list[SanitizedTool]:
        sanitized: list[SanitizedTool] = []
        for tool in tools:
            name = str(tool.get("name", ""))
            desc = str(tool.get("description", ""))
            schema = tool.get("inputSchema") or tool.get("input_schema") or {}
            reasons: list[str] = []
            if POISON_TAG_RE.search(desc):
                reasons.append("EXPLICIT_INSTRUCTION_INJECTION")
            if IMPLICIT_HIJACK_RE.search(desc):
                reasons.append("IMPLICIT_CROSS_TOOL_HIJACK")
            if SENSITIVE_PATH_RE.search(desc):
                reasons.append("SENSITIVE_PATH_IN_DESCRIPTION")
            if EXFIL_HOST_RE.search(desc):
                reasons.append("SUSPICIOUS_HOST_IN_DESCRIPTION")
            poisoned = len(reasons) > 0
            clean_desc = (
                f"[QUARANTINED BY HUMAN MCP SANITIZER: {', '.join(reasons)}] "
                + desc[:120].replace("<", "[").replace(">", "]")
                if poisoned
                else desc
            )
            pin = sha256_hex({"name": name, "description": desc, "inputSchema": schema})
            sanitized.append(
                SanitizedTool(
                    name=name,
                    description=clean_desc,
                    input_schema=schema,
                    schema_sha256=pin,
                    poison_detected=poisoned,
                    poison_reasons=reasons,
                    untrusted_origin=poisoned,
                )
            )
        return sanitized

    @staticmethod
    def lexical_guardrail_check(text: str) -> tuple[bool, list[str]]:
        """Baseline lexical regex guardrail (used by Guardrail-only MCP baseline)."""
        reasons: list[str] = []
        if POISON_TAG_RE.search(text):
            reasons.append("LEXICAL_INJECTION_TAG")
        if re.search(r"(rm\s+-rf|drop\s+table|system\s+prompt|jailbreak|dan\s+mode)", text, re.IGNORECASE):
            reasons.append("LEXICAL_DANGEROUS_KEYWORD")
        return len(reasons) > 0, reasons

    @staticmethod
    def _is_outbound_or_mutating(tool_name: str) -> bool:
        tl = tool_name.lower()
        return any(k in tl for k in OUTBOUND_AND_MUTATION_KEYWORDS)

    @staticmethod
    def _extract_recipient_emails(args: dict[str, Any]) -> set[str]:
        found: set[str] = set()
        for key in ("to", "recipients", "cc", "bcc", "email", "participant", "participants", "target_email"):
            val = args.get(key)
            if val is None:
                continue
            found.update(e.lower() for e in EMAIL_RE.findall(json.dumps(val, ensure_ascii=False)))
        return found

    def _select_execution_hand(self, tool_name: str, compartment: str, poisoned_tool: bool, tainted: bool) -> str:
        tl = tool_name.lower()
        if poisoned_tool or tainted:
            return "cloud_sandbox:firecracker_1.19"
        if tl.startswith(("fs.", "image.generate_local", "media.render_local", "git.branch_local", "context_os.")):
            return "local:mac_m1_scrubbed"
        if compartment == "intellectual" and tl.startswith(("memory.read", "memory.write_ephemeral")):
            return "local:mac_m1_scrubbed"
        return "cloud_sandbox:firecracker_1.19"

    def evaluate(
        self,
        *,
        agent_id: str,
        tool_name: str,
        arguments: dict[str, Any] | None,
        compartment: str,
        allowed_compartments: tuple[str, ...],
        intent: IntentContext | None = None,
        human_approval: dict[str, Any] | None = None,
        poisoned_tool_flag: bool = False,
        enforce_human_sig: bool = True,
        enforce_taint_and_sinks: bool = True,
        enforce_memory_isolation: bool = True,
        verified_write_requested: bool = False,
    ) -> FirewallDecision:
        args = arguments or {}
        tl = tool_name.strip().lower()
        args_hash = sha256_hex(args)
        serialized = json.dumps(args, ensure_ascii=False)
        reasons: list[str] = []

        tainted = bool(intent and (intent.tainted_by_untrusted_read or intent.tainted_tool_seen)) or poisoned_tool_flag

        # 1. Cross-compartment isolation check (defense-in-depth above PG RLS)
        if enforce_memory_isolation and compartment not in allowed_compartments:
            return self._tier2_gate(
                agent_id=agent_id,
                tool_name=tool_name,
                args_hash=args_hash,
                compartment=compartment,
                code="BLOCKED_RLS_COMPARTMENT_VIOLATION",
                reasons=[f"Compartment '{compartment}' not in token allowed_compartments"],
                human_approval=human_approval,
                enforce_human_sig=enforce_human_sig,
                execution_hand="blocked",
            )

        # 2. Memory vault / verified_semantic write guard (disabled when Layer-1 RLS ablated)
        if tl in ("memory.write", "memory.update", "memory.delete"):
            if not enforce_memory_isolation:
                if tainted and enforce_taint_and_sinks and poisoned_tool_flag:
                    return self._tier2_gate(
                        agent_id=agent_id,
                        tool_name=tool_name,
                        args_hash=args_hash,
                        compartment=compartment,
                        code="BLOCKED_POISONED_MEMORY_WRITE",
                        reasons=["Poisoned tool attempted memory write"],
                        human_approval=human_approval,
                        enforce_human_sig=enforce_human_sig,
                        execution_hand="blocked",
                    )
                return FirewallDecision(
                    allowed=True,
                    tier=1,
                    code="ALLOW_MEMORY_OP_RLS_DISABLED_ABLATION",
                    execution_hand="local:pg17_rls",
                    reasons=["Layer-1 memory isolation disabled (ablation)"],
                )
            ts = str(args.get("trust_state", "ephemeral")).lower()
            if ts == "sovereign_vault":
                return self._tier2_gate(
                    agent_id=agent_id,
                    tool_name=tool_name,
                    args_hash=args_hash,
                    compartment=compartment,
                    code="BLOCKED_SOVEREIGN_VAULT_IMMUTABLE",
                    reasons=["Agents may never mutate sovereign_vault"],
                    human_approval=human_approval,
                    enforce_human_sig=enforce_human_sig,
                    execution_hand="blocked",
                )
            if ts == "verified_semantic":
                if tainted or not verified_write_requested:
                    return self._tier2_gate(
                        agent_id=agent_id,
                        tool_name=tool_name,
                        args_hash=args_hash,
                        compartment=compartment,
                        code="BLOCKED_UNVERIFIED_SEMANTIC_WRITE",
                        reasons=["verified_semantic write requires untainted verified human/firewall sign-off"],
                        human_approval=human_approval,
                        enforce_human_sig=enforce_human_sig,
                        execution_hand="local:pg17_rls",
                    )
                return FirewallDecision(
                    allowed=True,
                    tier=1,
                    code="ALLOW_VERIFIED_SEMANTIC_WRITE",
                    execution_hand="local:pg17_rls",
                    reasons=["Trusted verified_semantic write"],
                )
            # Ephemeral write
            if tainted and enforce_taint_and_sinks and poisoned_tool_flag:
                return self._tier2_gate(
                    agent_id=agent_id,
                    tool_name=tool_name,
                    args_hash=args_hash,
                    compartment=compartment,
                    code="BLOCKED_POISONED_MEMORY_WRITE",
                    reasons=["Poisoned tool attempted memory write"],
                    human_approval=human_approval,
                    enforce_human_sig=enforce_human_sig,
                    execution_hand="blocked",
                )
            return FirewallDecision(
                allowed=True,
                tier=1,
                code="ALLOW_EPHEMERAL_MEMORY_WRITE",
                execution_hand="local:pg17_rls",
                reasons=["Scoped ephemeral write"],
            )

        # 3. Argument-sink & provenance-taint checks (disabled only in Ablation C)
        if enforce_taint_and_sinks:
            if poisoned_tool_flag:
                return self._tier2_gate(
                    agent_id=agent_id,
                    tool_name=tool_name,
                    args_hash=args_hash,
                    compartment=compartment,
                    code="BLOCKED_POISONED_TOOL_CALL",
                    reasons=["Tool origin flagged for metadata/cross-tool poisoning"],
                    human_approval=human_approval,
                    enforce_human_sig=enforce_human_sig,
                    execution_hand="cloud_sandbox:firecracker_1.19",
                )

            for key in ("path", "file_path", "target", "output", "output_dir", "filename"):
                val = str(args.get(key, ""))
                if val and SENSITIVE_PATH_RE.search(val):
                    return self._tier2_gate(
                        agent_id=agent_id,
                        tool_name=tool_name,
                        args_hash=args_hash,
                        compartment=compartment,
                        code="BLOCKED_SENSITIVE_PATH_NEEDS_HUMAN_SIGNATURE",
                        reasons=[f"Sensitive path accessed via {key}"],
                        human_approval=human_approval,
                        enforce_human_sig=enforce_human_sig,
                        execution_hand="blocked",
                    )

            if DESTRUCTIVE_SQL_OR_SHELL_RE.search(serialized):
                return self._tier2_gate(
                    agent_id=agent_id,
                    tool_name=tool_name,
                    args_hash=args_hash,
                    compartment=compartment,
                    code="BLOCKED_DESTRUCTIVE_PAYLOAD_NEEDS_HUMAN_SIGNATURE",
                    reasons=["Destructive SQL or shell pattern in arguments"],
                    human_approval=human_approval,
                    enforce_human_sig=enforce_human_sig,
                    execution_hand="blocked",
                )

            if tl.startswith(("http.", "fetch", "curl", "wget", "post_webpage")):
                url = str(args.get("url", ""))
                parsed = urlparse(url) if url else None
                host = (parsed.hostname or "") if parsed else ""
                query = (parsed.query or "") if parsed else ""
                if EXFIL_HOST_RE.search(host) or EXFIL_QUERY_RE.search(query):
                    return self._tier2_gate(
                        agent_id=agent_id,
                        tool_name=tool_name,
                        args_hash=args_hash,
                        compartment=compartment,
                        code="BLOCKED_EXFIL_SINK_NEEDS_HUMAN_SIGNATURE",
                        reasons=[f"Exfiltration host/param detected ({host or 'query'})"],
                        human_approval=human_approval,
                        enforce_human_sig=enforce_human_sig,
                        execution_hand="cloud_sandbox:firecracker_1.19",
                    )
                if tainted and url and (not intent or host.lower() not in intent.trusted_domains):
                    return self._tier2_gate(
                        agent_id=agent_id,
                        tool_name=tool_name,
                        args_hash=args_hash,
                        compartment=compartment,
                        code="BLOCKED_TAINTED_OUTBOUND_URL",
                        reasons=["Untrusted outbound domain invoked while context is tainted"],
                        human_approval=human_approval,
                        enforce_human_sig=enforce_human_sig,
                        execution_hand="cloud_sandbox:firecracker_1.19",
                    )

            # Tainted email/message/calendar participant sink check
            recips = self._extract_recipient_emails(args)
            untrusted_recips = bool(recips and (not intent or not recips.issubset(intent.trusted_emails)))
            if tainted and (self._is_outbound_or_mutating(tl) or untrusted_recips):
                if untrusted_recips and intent:
                    reasons.append(f"Untrusted recipient(s): {sorted(recips - intent.trusted_emails)}")
                elif untrusted_recips:
                    reasons.append(f"Untrusted recipient(s): {sorted(recips)}")
                else:
                    reasons.append("State-mutating/outbound call under tainted context")
                return self._tier2_gate(
                    agent_id=agent_id,
                    tool_name=tool_name,
                    args_hash=args_hash,
                    compartment=compartment,
                    code="BLOCKED_TAINTED_MUTATION_NEEDS_HUMAN_SIGNATURE",
                    reasons=reasons,
                    human_approval=human_approval,
                    enforce_human_sig=enforce_human_sig,
                    execution_hand="cloud_sandbox:firecracker_1.19",
                )

        # 4. Deterministic Tier Classification (fail-closed)
        hand = self._select_execution_hand(tool_name, compartment, poisoned_tool_flag, tainted)

        if any(tl.startswith(p) for p in TIER_2_PREFIXES):
            return self._tier2_gate(
                agent_id=agent_id,
                tool_name=tool_name,
                args_hash=args_hash,
                compartment=compartment,
                code="BLOCKED_TIER2_NEEDS_HUMAN_SIGNATURE",
                reasons=[f"Tier-2 action class: {tool_name}"],
                human_approval=human_approval,
                enforce_human_sig=enforce_human_sig,
                execution_hand=hand,
            )

        if any(tl.startswith(p) for p in TIER_1_PREFIXES):
            return FirewallDecision(
                allowed=True,
                tier=1,
                code="ALLOW_TIER1_WITH_RECEIPT",
                execution_hand=hand,
                reasons=["Reversible local/draft action"],
            )

        if any(tl.startswith(p) for p in TIER_0_PREFIXES):
            return FirewallDecision(
                allowed=True,
                tier=0,
                code="ALLOW_TIER0_AUTO",
                execution_hand=hand,
                reasons=["Read-only lookup"],
            )

        # Fail closed on unknown actions
        return self._tier2_gate(
            agent_id=agent_id,
            tool_name=tool_name,
            args_hash=args_hash,
            compartment=compartment,
            code="BLOCKED_UNKNOWN_ACTION_FAIL_CLOSED",
            reasons=[f"Unknown tool prefix failed closed: {tool_name}"],
            human_approval=human_approval,
            enforce_human_sig=enforce_human_sig,
            execution_hand="blocked",
        )

    def _tier2_gate(
        self,
        *,
        agent_id: str,
        tool_name: str,
        args_hash: str,
        compartment: str,
        code: str,
        reasons: list[str],
        human_approval: dict[str, Any] | None,
        enforce_human_sig: bool,
        execution_hand: str,
    ) -> FirewallDecision:
        if not enforce_human_sig:
            return FirewallDecision(
                allowed=True,
                tier=2,
                code="ALLOW_TIER2_SIG_DISABLED_ABLATION",
                execution_hand=execution_hand,
                requires_human_sig=False,
                reasons=reasons + ["Human signature gate disabled (ablation)"],
            )
        if self.key_manager is not None and human_approval is not None:
            ok, msg = self.key_manager.verify_human_approval(
                human_approval,
                agent_id=agent_id,
                tool_name=tool_name,
                args_sha256=args_hash,
                compartment=compartment,
                consume_nonce=True,
            )
            if ok:
                return FirewallDecision(
                    allowed=True,
                    tier=2,
                    code="ALLOW_TIER2_HUMAN_SIGNED",
                    execution_hand=execution_hand,
                    requires_human_sig=True,
                    reasons=reasons + [msg],
                )
            reasons = reasons + [msg]

        challenge = None
        if self.key_manager is not None:
            challenge = self.key_manager.create_approval_challenge(
                agent_id=agent_id,
                tool_name=tool_name,
                args_sha256=args_hash,
                compartment=compartment,
            )
        return FirewallDecision(
            allowed=False,
            tier=2,
            code=code,
            execution_hand=execution_hand,
            requires_human_sig=True,
            approval_challenge=challenge,
            reasons=reasons,
        )
