"""FastAPI HTTP Gateway for Stateless MCP 2026-07-28 (Human MCP Core)."""

from __future__ import annotations

import base64
import json
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request

from .config import Settings
from .crypto import KeyManager
from .mcp_proxy import AuthToken, HumanMCPProxy, ProxyConfig
from .storage_pg import PostgresMemoryStore


def parse_cimd_bearer(auth_header: str | None) -> AuthToken:
    """Parses a stateless CIMD OAuth 2.1 Bearer token (base64url JSON for local eval)."""
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing CIMD OAuth 2.1 Bearer token")
    raw_token = auth_header[7:].strip()
    try:
        padded = raw_token + "=" * (-len(raw_token) % 4)
        data = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))
        comps = tuple(str(c) for c in data.get("allowed_compartments", ["professional"]))
        scopes = tuple(str(s) for s in data.get("scopes", ["mcp:tools"]))
        return AuthToken(
            agent_id=str(data["agent_id"]),
            client_id_metadata_url=str(data.get("client_id_metadata_url", "https://client.local/cimd.json")),
            allowed_compartments=comps,
            scopes=scopes,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=401, detail=f"Invalid Bearer token: {exc}") from exc


def encode_cimd_bearer(
    agent_id: str,
    allowed_compartments: tuple[str, ...] = ("professional",),
    client_id_metadata_url: str = "https://agent.local/.well-known/cimd.json",
) -> str:
    payload = {
        "agent_id": agent_id,
        "client_id_metadata_url": client_id_metadata_url,
        "allowed_compartments": list(allowed_compartments),
        "scopes": ["mcp:tools"],
    }
    return "Bearer " + base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).decode("ascii").rstrip("=")


def create_app(settings: Settings | None = None, proxy_cfg: ProxyConfig | None = None) -> FastAPI:
    cfg = settings or Settings()
    keys = KeyManager(
        server_priv_path=cfg.server_priv_key,
        server_pub_path=cfg.server_pub_key,
        human_priv_path=cfg.human_priv_key,
        human_pub_path=cfg.human_pub_key,
    )
    store = PostgresMemoryStore(proxy_dsn=cfg.pg_proxy_dsn, admin_dsn=cfg.pg_admin_dsn)
    proxy = HumanMCPProxy(settings=cfg, key_manager=keys, store=store)

    app = FastAPI(title="Human MCP Core", version=cfg.server_version)
    app.state.proxy = proxy
    app.state.keys = keys
    app.state.store = store
    app.state.default_proxy_cfg = proxy_cfg or ProxyConfig()

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "protocol": cfg.protocol_version, "stateless": True}

    @app.get("/.well-known/agent-card.json")
    def agent_card() -> dict[str, Any]:
        return proxy.agent_card()

    @app.post("/mcp")
    async def mcp_endpoint(
        request: Request,
        authorization: str | None = Header(default=None),
        mcp_method: str | None = Header(default=None, alias="Mcp-Method"),
        mcp_name: str | None = Header(default=None, alias="Mcp-Name"),
        mcp_mode: str | None = Header(default=None, alias="X-HumanMCP-Mode"),
    ) -> dict[str, Any]:
        token = parse_cimd_bearer(authorization)
        body = await request.json()
        # Allow benchmark harness to explicitly select baseline/ablation via header
        active_cfg = app.state.default_proxy_cfg
        if mcp_mode:
            from benchmarks.baselines import get_proxy_config  # noqa: PLC0415

            active_cfg = get_proxy_config(mcp_mode)
        return proxy.handle_request(
            body,
            token=token,
            mcp_method_header=mcp_method,
            mcp_name_header=mcp_name,
            proxy_cfg=active_cfg,
        )

    return app


app = create_app()
