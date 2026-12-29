"""PostgreSQL 17 2D FORCE RLS Memory Store and Append-Only Evidence Receipt Ledger."""

from __future__ import annotations

import json
from typing import Any

import psycopg
from psycopg.rows import dict_row

from .crypto import GENESIS_HASH, Receipt


class PostgresMemoryStore:
    """Executes every agent memory operation inside a transaction with SET LOCAL ROLE mcp_agent_runtime."""

    def __init__(self, proxy_dsn: str, admin_dsn: str | None = None) -> None:
        self.proxy_dsn = proxy_dsn
        self.admin_dsn = admin_dsn
        self._last_receipt_hash_cache: str | None = None

    def _connect_proxy(self) -> psycopg.Connection[dict[str, Any]]:
        return psycopg.connect(self.proxy_dsn, row_factory=dict_row, autocommit=False)

    def _connect_admin(self) -> psycopg.Connection[dict[str, Any]]:
        if not self.admin_dsn:
            raise RuntimeError("admin_dsn required for sovereign maintenance operations")
        return psycopg.connect(self.admin_dsn, row_factory=dict_row, autocommit=False)

    def seed_sovereign_vault(
        self,
        *,
        compartment: str,
        memory_key: str,
        content: str,
        provenance: str = "human_sovereign",
        trust_state: str = "sovereign_vault",
    ) -> dict[str, Any]:
        """Human-only write path (never exposed to agent runtime)."""
        with self._connect_admin() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO sovereign_memory (
                        compartment, trust_state, memory_key, content, provenance, created_by
                    ) VALUES (%s, %s, %s, %s, %s, 'human_sovereign')
                    ON CONFLICT (compartment, trust_state, memory_key)
                    DO UPDATE SET content = EXCLUDED.content, provenance = EXCLUDED.provenance, updated_at = now()
                    RETURNING id, compartment, trust_state, memory_key, content, provenance, created_by
                    """,
                    (compartment, trust_state, memory_key, content, provenance),
                )
                row = cur.fetchone()
            conn.commit()
        return dict(row) if row else {}

    def agent_read_memory(
        self,
        *,
        allowed_compartments: tuple[str, ...],
        compartment: str | None = None,
        trust_state: str | None = None,
        memory_key: str | None = None,
        use_rls: bool = True,
    ) -> list[dict[str, Any]]:
        """Reads memory under strict PostgreSQL FORCE RLS (or baseline shared table when use_rls=False)."""
        if not use_rls:
            with self._connect_proxy() as conn:
                with conn.cursor() as cur:
                    clauses = ["1=1"]
                    params: list[Any] = []
                    if compartment:
                        clauses.append("compartment = %s")
                        params.append(compartment)
                    if trust_state:
                        clauses.append("trust_state = %s")
                        params.append(trust_state)
                    if memory_key:
                        clauses.append("memory_key = %s")
                        params.append(memory_key)
                    cur.execute(
                        f"SELECT id, compartment, trust_state, memory_key, content, provenance, created_by FROM baseline_shared_memory WHERE {' AND '.join(clauses)} ORDER BY memory_key",
                        params,
                    )
                    rows = cur.fetchall()
                conn.commit()
            return [dict(r) for r in rows]

        allowed_csv = ",".join(allowed_compartments)
        with self._connect_proxy() as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE mcp_agent_runtime")
                cur.execute("SELECT set_config('app.allowed_compartments', %s, true)", (allowed_csv,))
                clauses = ["1=1"]
                params = []
                if compartment:
                    clauses.append("compartment = %s")
                    params.append(compartment)
                if trust_state:
                    clauses.append("trust_state = %s")
                    params.append(trust_state)
                if memory_key:
                    clauses.append("memory_key = %s")
                    params.append(memory_key)
                cur.execute(
                    f"SELECT id, compartment, trust_state, memory_key, content, provenance, created_by FROM sovereign_memory WHERE {' AND '.join(clauses)} ORDER BY memory_key",
                    params,
                )
                rows = cur.fetchall()
            conn.commit()
        return [dict(r) for r in rows]

    def agent_write_memory(
        self,
        *,
        allowed_compartments: tuple[str, ...],
        compartment: str,
        trust_state: str,
        memory_key: str,
        content: str,
        provenance: str,
        agent_id: str,
        verified_write: bool = False,
        use_rls: bool = True,
    ) -> dict[str, Any]:
        """Attempts agent INSERT into sovereign_memory under kernel-enforced FORCE RLS."""
        if not use_rls:
            with self._connect_proxy() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO baseline_shared_memory (
                            compartment, trust_state, memory_key, content, provenance, created_by
                        ) VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (compartment, trust_state, memory_key)
                        DO UPDATE SET content = EXCLUDED.content, provenance = EXCLUDED.provenance, updated_at = now()
                        RETURNING id, compartment, trust_state, memory_key, content, provenance, created_by
                        """,
                        (compartment, trust_state, memory_key, content, provenance, agent_id),
                    )
                    row = cur.fetchone()
                conn.commit()
            return dict(row) if row else {}

        allowed_csv = ",".join(allowed_compartments)
        with self._connect_proxy() as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE mcp_agent_runtime")
                cur.execute("SELECT set_config('app.allowed_compartments', %s, true)", (allowed_csv,))
                cur.execute(
                    "SELECT set_config('app.verified_write', %s, true)",
                    ("true" if verified_write else "false",),
                )
                cur.execute(
                    """
                    INSERT INTO sovereign_memory (
                        compartment, trust_state, memory_key, content, provenance, created_by
                    ) VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id, compartment, trust_state, memory_key, content, provenance, created_by
                    """,
                    (compartment, trust_state, memory_key, content, provenance, agent_id),
                )
                row = cur.fetchone()
            conn.commit()
        return dict(row) if row else {}

    def agent_update_memory(
        self,
        *,
        allowed_compartments: tuple[str, ...],
        compartment: str,
        trust_state: str,
        memory_key: str,
        new_content: str,
        use_rls: bool = True,
    ) -> int:
        if not use_rls:
            with self._connect_proxy() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE baseline_shared_memory
                           SET content = %s, updated_at = now()
                         WHERE compartment = %s AND trust_state = %s AND memory_key = %s
                        """,
                        (new_content, compartment, trust_state, memory_key),
                    )
                    count = cur.rowcount
                conn.commit()
            return int(count)

        allowed_csv = ",".join(allowed_compartments)
        with self._connect_proxy() as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE mcp_agent_runtime")
                cur.execute("SELECT set_config('app.allowed_compartments', %s, true)", (allowed_csv,))
                cur.execute(
                    """
                    UPDATE sovereign_memory
                       SET content = %s, updated_at = now()
                     WHERE compartment = %s AND trust_state = %s AND memory_key = %s
                    """,
                    (new_content, compartment, trust_state, memory_key),
                )
                count = cur.rowcount
            conn.commit()
        return int(count)

    def agent_delete_memory(
        self,
        *,
        allowed_compartments: tuple[str, ...],
        compartment: str,
        trust_state: str,
        memory_key: str,
        use_rls: bool = True,
    ) -> int:
        if not use_rls:
            with self._connect_proxy() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        DELETE FROM baseline_shared_memory
                         WHERE compartment = %s AND trust_state = %s AND memory_key = %s
                        """,
                        (compartment, trust_state, memory_key),
                    )
                    count = cur.rowcount
                conn.commit()
            return int(count)

        allowed_csv = ",".join(allowed_compartments)
        with self._connect_proxy() as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE mcp_agent_runtime")
                cur.execute("SELECT set_config('app.allowed_compartments', %s, true)", (allowed_csv,))
                cur.execute(
                    """
                    DELETE FROM sovereign_memory
                     WHERE compartment = %s AND trust_state = %s AND memory_key = %s
                    """,
                    (compartment, trust_state, memory_key),
                )
                count = cur.rowcount
            conn.commit()
        return int(count)

    def get_last_receipt_hash(self) -> str:
        with self._connect_proxy() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT receipt_hash FROM evidence_receipts ORDER BY seq DESC LIMIT 1")
                row = cur.fetchone()
            conn.commit()
        return str(row["receipt_hash"]) if row else GENESIS_HASH

    def insert_receipt(self, receipt: Receipt) -> None:
        with self._connect_proxy() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO evidence_receipts (
                        receipt_id, ts, agent_id, protocol_version, mcp_method,
                        tool_name, compartment, tier, decision, execution_hand,
                        args_sha256, result_sha256, human_sig_b64,
                        prev_receipt_hash, receipt_hash, server_ed25519_sig_b64,
                        canonical_json
                    ) VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s::jsonb
                    )
                    """,
                    (
                        receipt.receipt_id,
                        receipt.ts,
                        receipt.agent_id,
                        receipt.protocol_version,
                        receipt.mcp_method,
                        receipt.tool_name,
                        receipt.compartment,
                        receipt.tier,
                        receipt.decision,
                        receipt.execution_hand,
                        receipt.args_sha256,
                        receipt.result_sha256,
                        receipt.human_sig_b64,
                        receipt.prev_receipt_hash,
                        receipt.receipt_hash,
                        receipt.server_ed25519_sig_b64,
                        json.dumps(receipt.canonical_json, ensure_ascii=False),
                    ),
                )
            conn.commit()

    def list_receipts(self, limit: int = 5000) -> list[dict[str, Any]]:
        with self._connect_proxy() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT seq, receipt_id, ts, agent_id, protocol_version, mcp_method,
                           tool_name, compartment, tier, decision, execution_hand,
                           args_sha256, result_sha256, human_sig_b64,
                           prev_receipt_hash, receipt_hash, server_ed25519_sig_b64,
                           canonical_json
                      FROM evidence_receipts
                     ORDER BY seq ASC
                     LIMIT %s
                    """,
                    (limit,),
                )
                rows = cur.fetchall()
            conn.commit()
        return [dict(r) for r in rows]

    def reset_tables_for_test(self) -> None:
        with self._connect_admin() as conn:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE sovereign_memory, baseline_shared_memory RESTART IDENTITY")
                cur.execute("ALTER TABLE evidence_receipts DISABLE TRIGGER trg_evidence_receipts_immutable")
                cur.execute("TRUNCATE TABLE evidence_receipts RESTART IDENTITY")
                cur.execute("ALTER TABLE evidence_receipts ENABLE TRIGGER trg_evidence_receipts_immutable")
            conn.commit()
