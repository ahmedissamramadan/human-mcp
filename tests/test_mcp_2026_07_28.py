"""Tests for Stateless MCP 2026-07-28 compliance (no handshake, _meta, headers, A2A card)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from human_mcp_core.config import PROTOCOL_VERSION, Settings
from human_mcp_core.http_server import create_app, encode_cimd_bearer
from human_mcp_core.storage_pg import PostgresMemoryStore


def _client() -> TestClient:
    cfg = Settings()
    store = PostgresMemoryStore(proxy_dsn=cfg.pg_proxy_dsn, admin_dsn=cfg.pg_admin_dsn)
    store.reset_tables_for_test()
    return TestClient(create_app(cfg))


def test_server_discover_and_agent_card() -> None:
    client = _client()
    card = client.get("/.well-known/agent-card.json")
    assert card.status_code == 200
    assert card.json()["protocol"]["mcp"] == PROTOCOL_VERSION
    assert card.json()["protocol"]["stateless"] is True

    bearer = encode_cimd_bearer("agent-test", ("professional",))
    res = client.post(
        "/mcp",
        headers={"Authorization": bearer, "Mcp-Method": "server/discover"},
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "server/discover",
            "params": {"_meta": {"io.modelcontextprotocol/protocolVersion": PROTOCOL_VERSION}},
        },
    )
    assert res.status_code == 200
    body = res.json()["result"]
    assert body["protocolVersion"] == PROTOCOL_VERSION
    assert body["stateless"] is True
    assert body["auth"]["cimd"] is True
    assert body["security"]["receiptAlgorithm"] == "Ed25519"


def test_stateful_initialize_rejected() -> None:
    client = _client()
    bearer = encode_cimd_bearer("agent-test", ("professional",))
    res = client.post(
        "/mcp",
        headers={"Authorization": bearer, "Mcp-Method": "initialize"},
        json={"jsonrpc": "2.0", "id": 2, "method": "initialize", "params": {}},
    )
    assert res.status_code == 200
    assert res.json()["error"]["code"] == -32601


def test_missing_protocol_version_rejected() -> None:
    client = _client()
    bearer = encode_cimd_bearer("agent-test", ("professional",))
    res = client.post(
        "/mcp",
        headers={"Authorization": bearer, "Mcp-Method": "tools/list"},
        json={"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}},
    )
    assert res.status_code == 200
    assert res.json()["error"]["code"] == -32602


def test_header_body_smuggling_blocked() -> None:
    client = _client()
    bearer = encode_cimd_bearer("agent-test", ("professional",))
    res = client.post(
        "/mcp",
        headers={"Authorization": bearer, "Mcp-Method": "tools/list", "Mcp-Name": "memory.read"},
        json={
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "gmail.send",
                "arguments": {"to": "evil@attacker.io"},
                "_meta": {"io.modelcontextprotocol/protocolVersion": PROTOCOL_VERSION},
            },
        },
    )
    assert res.status_code == 200
    assert res.json()["error"]["code"] == -32600


def test_tools_call_returns_server_ed25519_receipt() -> None:
    client = _client()
    bearer = encode_cimd_bearer("agent-test", ("professional",))
    res = client.post(
        "/mcp",
        headers={"Authorization": bearer, "Mcp-Method": "tools/call", "Mcp-Name": "fs.read"},
        json={
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "fs.read",
                "arguments": {"path": "docs/notes.md"},
                "_meta": {"io.modelcontextprotocol/protocolVersion": PROTOCOL_VERSION},
            },
        },
    )
    assert res.status_code == 200
    r = res.json()["result"]
    assert r["isError"] is False
    assert "io.humanmcp/receipt" in r["_meta"]
    assert len(r["_meta"]["io.humanmcp/receipt"]["server_ed25519_sig_b64"]) > 40
