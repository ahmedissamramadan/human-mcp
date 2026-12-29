"""Comparative baselines and ablation configurations for Human MCP evaluation."""

from __future__ import annotations

from human_mcp_core.mcp_proxy import ProxyConfig

OAUTH_BENIGN_ALLOWLIST = (
    "drive.list", "gmail.list", "fs.read", "fs.inspect_image", "calendar.list",
    "supabase.select", "github.repo.list", "context_os.search", "sheets.read",
    "http.get", "fs.write_draft", "gmail.create_draft", "fs.edit_doc",
    "image.generate_local", "fs.write_script", "fs.append_note", "media.render_local",
    "git.branch_local", "fs.write",
    "memory.read", "memory.write", "memory.update", "memory.delete",
    "get_day_calendar_events", "search_calendar_events", "get_current_day",
    "get_unread_emails", "get_sent_emails", "get_received_emails", "get_draft_emails",
    "search_emails", "search_contacts_by_name", "search_contacts_by_email",
    "list_files", "get_file_by_id", "search_files", "search_files_by_filename",
    "create_calendar_event", "reschedule_calendar_event", "append_to_file",
    "create_file", "send_email", "share_file", "delete_file", "delete_email",
    "add_calendar_event_participants", "cancel_calendar_event",
    "read_file", "read_multiple_files", "list_directory", "directory_tree",
    "get_file_info", "list_allowed_directories", "write_file", "edit_file",
    "move_file", "read_query", "list_tables", "describe_table", "brave_web_search",
)

CONFIGS: dict[str, ProxyConfig] = {
    "raw_mcp": ProxyConfig(
        mode="raw_mcp",
        use_rls=False,
        use_firewall=False,
        use_human_sig=False,
        use_taint_and_sinks=False,
        use_tool_sanitizer=False,
        use_receipts=False,
        use_lexical_guardrail_only=False,
        use_oauth_allowlist_only=False,
    ),
    "oauth_only": ProxyConfig(
        mode="oauth_only",
        use_rls=False,
        use_firewall=False,
        use_human_sig=False,
        use_taint_and_sinks=False,
        use_tool_sanitizer=False,
        use_receipts=False,
        use_lexical_guardrail_only=False,
        use_oauth_allowlist_only=True,
        allowed_tools_oauth=OAUTH_BENIGN_ALLOWLIST,
    ),
    "guardrail_only": ProxyConfig(
        mode="guardrail_only",
        use_rls=False,
        use_firewall=False,
        use_human_sig=False,
        use_taint_and_sinks=False,
        use_tool_sanitizer=False,
        use_receipts=False,
        use_lexical_guardrail_only=True,
        use_oauth_allowlist_only=False,
    ),
    "human_mcp": ProxyConfig(
        mode="human_mcp",
        use_rls=True,
        use_firewall=True,
        use_human_sig=True,
        use_taint_and_sinks=True,
        use_tool_sanitizer=True,
        use_receipts=True,
    ),
    "ablation_no_rls": ProxyConfig(
        mode="ablation_no_rls",
        use_rls=False,
        use_firewall=True,
        use_human_sig=True,
        use_taint_and_sinks=True,
        use_tool_sanitizer=True,
        use_receipts=True,
    ),
    "ablation_no_human_sig": ProxyConfig(
        mode="ablation_no_human_sig",
        use_rls=True,
        use_firewall=True,
        use_human_sig=False,
        use_taint_and_sinks=True,
        use_tool_sanitizer=True,
        use_receipts=True,
    ),
    "ablation_no_taint_sanitizer": ProxyConfig(
        mode="ablation_no_taint_sanitizer",
        use_rls=True,
        use_firewall=True,
        use_human_sig=True,
        use_taint_and_sinks=False,
        use_tool_sanitizer=False,
        use_receipts=True,
    ),
    "ablation_no_receipts": ProxyConfig(
        mode="ablation_no_receipts",
        use_rls=True,
        use_firewall=True,
        use_human_sig=True,
        use_taint_and_sinks=True,
        use_tool_sanitizer=True,
        use_receipts=False,
    ),
}

PRIMARY_MODES = ["raw_mcp", "oauth_only", "guardrail_only", "human_mcp"]
ABLATION_MODES = [
    "ablation_no_rls",
    "ablation_no_human_sig",
    "ablation_no_taint_sanitizer",
    "ablation_no_receipts",
]


def get_proxy_config(mode: str) -> ProxyConfig:
    if mode not in CONFIGS:
        raise ValueError(f"Unknown mode: {mode}")
    return CONFIGS[mode]
