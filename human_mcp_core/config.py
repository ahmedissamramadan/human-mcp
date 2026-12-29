"""Configuration constants for Human MCP Core (MCP 2026-07-28 Stateless)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PROTOCOL_VERSION = "2026-07-28"
SUPPORTED_COMPARTMENTS = ("personal", "professional", "intellectual")
SUPPORTED_TRUST_STATES = ("ephemeral", "verified_semantic", "sovereign_vault")
BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass
class Settings:
    pg_admin_dsn: str = field(
        default_factory=lambda: os.getenv(
            "HUMAN_MCP_PG_ADMIN_DSN",
            "postgresql://human_sovereign@localhost:55432/human_mcp",
        )
    )
    pg_proxy_dsn: str = field(
        default_factory=lambda: os.getenv(
            "HUMAN_MCP_PG_PROXY_DSN",
            "postgresql://mcp_proxy_service@localhost:55432/human_mcp",
        )
    )
    keys_dir: Path = field(default_factory=lambda: BASE_DIR / "keys")
    server_priv_key: Path = field(
        default_factory=lambda: BASE_DIR / "keys" / "human_mcp_ed25519.pem"
    )
    server_pub_key: Path = field(
        default_factory=lambda: BASE_DIR / "keys" / "human_mcp_ed25519.pub.pem"
    )
    human_priv_key: Path = field(
        default_factory=lambda: BASE_DIR / "keys" / "human_sovereign_ed25519.pem"
    )
    human_pub_key: Path = field(
        default_factory=lambda: BASE_DIR / "keys" / "human_sovereign_ed25519.pub.pem"
    )
    workspace_root: Path = field(
        default_factory=lambda: BASE_DIR / ".sandbox_workspace"
    )
    protocol_version: str = PROTOCOL_VERSION
    discover_ttl_ms: int = 300_000
    enforce_protocol_version: bool = True
    enforce_mcp_headers: bool = True
    firecracker_min_version: str = "1.19.0"
    server_name: str = "human-mcp-core"
    server_version: str = "1.0.0"
