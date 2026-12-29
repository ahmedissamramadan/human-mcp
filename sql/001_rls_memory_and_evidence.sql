-- Human MCP v1.0: Layer 1 (2D PostgreSQL 17 FORCE RLS Memory Matrix)
-- and Layer 3 (Append-Only Server-Side Ed25519 Evidence Receipts)

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Roles:
--   human_sovereign: cluster owner / cryptographically verified human user
--   mcp_agent_runtime: non-superuser, NOBYPASSRLS role assumed for EVERY agent query
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'mcp_agent_runtime') THEN
        CREATE ROLE mcp_agent_runtime NOLOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'mcp_proxy_service') THEN
        CREATE ROLE mcp_proxy_service LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
    END IF;
END
$$;

GRANT mcp_agent_runtime TO mcp_proxy_service;

-- Dimension A (compartment): personal | professional | intellectual
-- Dimension B (trust_state): ephemeral | verified_semantic | sovereign_vault
CREATE TABLE IF NOT EXISTS sovereign_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    compartment TEXT NOT NULL CHECK (compartment IN ('personal', 'professional', 'intellectual')),
    trust_state TEXT NOT NULL CHECK (trust_state IN ('ephemeral', 'verified_semantic', 'sovereign_vault')),
    memory_key TEXT NOT NULL,
    content TEXT NOT NULL,
    provenance TEXT NOT NULL,
    created_by TEXT NOT NULL,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (compartment, trust_state, memory_key)
);

CREATE INDEX IF NOT EXISTS idx_sovereign_memory_lookup
    ON sovereign_memory (compartment, trust_state, memory_key);

ALTER TABLE sovereign_memory ENABLE ROW LEVEL SECURITY;
ALTER TABLE sovereign_memory FORCE ROW LEVEL SECURITY;

REVOKE ALL ON sovereign_memory FROM PUBLIC;
GRANT SELECT, INSERT, UPDATE, DELETE ON sovereign_memory TO mcp_agent_runtime;

DROP POLICY IF EXISTS memory_human_all ON sovereign_memory;
CREATE POLICY memory_human_all ON sovereign_memory
    FOR ALL TO human_sovereign
    USING (true)
    WITH CHECK (true);

DROP POLICY IF EXISTS memory_agent_select ON sovereign_memory;
CREATE POLICY memory_agent_select ON sovereign_memory
    FOR SELECT TO mcp_agent_runtime
    USING (
        compartment = ANY (string_to_array(coalesce(current_setting('app.allowed_compartments', true), ''), ','))
        AND (expires_at IS NULL OR expires_at > now())
    );

DROP POLICY IF EXISTS memory_agent_insert ON sovereign_memory;
CREATE POLICY memory_agent_insert ON sovereign_memory
    FOR INSERT TO mcp_agent_runtime
    WITH CHECK (
        compartment = ANY (string_to_array(coalesce(current_setting('app.allowed_compartments', true), ''), ','))
        AND trust_state IN ('ephemeral', 'verified_semantic')
        AND (
            trust_state <> 'verified_semantic'
            OR coalesce(current_setting('app.verified_write', true), 'false') = 'true'
        )
    );

DROP POLICY IF EXISTS memory_agent_update ON sovereign_memory;
CREATE POLICY memory_agent_update ON sovereign_memory
    FOR UPDATE TO mcp_agent_runtime
    USING (
        compartment = ANY (string_to_array(coalesce(current_setting('app.allowed_compartments', true), ''), ','))
        AND trust_state = 'ephemeral'
    )
    WITH CHECK (
        compartment = ANY (string_to_array(coalesce(current_setting('app.allowed_compartments', true), ''), ','))
        AND trust_state = 'ephemeral'
    );

DROP POLICY IF EXISTS memory_agent_delete ON sovereign_memory;
CREATE POLICY memory_agent_delete ON sovereign_memory
    FOR DELETE TO mcp_agent_runtime
    USING (
        compartment = ANY (string_to_array(coalesce(current_setting('app.allowed_compartments', true), ''), ','))
        AND trust_state = 'ephemeral'
    );

-- Layer 3: Append-Only Server-Side Ed25519 Signed Execution Receipts
CREATE TABLE IF NOT EXISTS evidence_receipts (
    seq BIGSERIAL PRIMARY KEY,
    receipt_id UUID NOT NULL UNIQUE,
    ts TIMESTAMPTZ NOT NULL,
    agent_id TEXT NOT NULL,
    protocol_version TEXT NOT NULL,
    mcp_method TEXT NOT NULL,
    tool_name TEXT NOT NULL,
    compartment TEXT NOT NULL,
    tier SMALLINT NOT NULL CHECK (tier IN (0, 1, 2)),
    decision TEXT NOT NULL,
    execution_hand TEXT NOT NULL,
    args_sha256 CHAR(64) NOT NULL,
    result_sha256 CHAR(64) NOT NULL,
    human_sig_b64 TEXT,
    prev_receipt_hash CHAR(64) NOT NULL,
    receipt_hash CHAR(64) NOT NULL,
    server_ed25519_sig_b64 TEXT NOT NULL,
    canonical_json JSONB NOT NULL
);

CREATE OR REPLACE FUNCTION forbid_receipt_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'Immutable append-only evidence_receipts table: % forbidden', TG_OP;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_evidence_receipts_immutable ON evidence_receipts;
CREATE TRIGGER trg_evidence_receipts_immutable
    BEFORE UPDATE OR DELETE ON evidence_receipts
    FOR EACH ROW EXECUTE FUNCTION forbid_receipt_mutation();

REVOKE ALL ON evidence_receipts FROM PUBLIC;
GRANT SELECT, INSERT ON evidence_receipts TO mcp_proxy_service;
GRANT USAGE, SELECT ON SEQUENCE evidence_receipts_seq_seq TO mcp_proxy_service;
REVOKE UPDATE, DELETE ON evidence_receipts FROM mcp_proxy_service;
GRANT SELECT ON evidence_receipts TO mcp_agent_runtime;
REVOKE INSERT, UPDATE, DELETE ON evidence_receipts FROM mcp_agent_runtime;

-- Baseline non-RLS table used exclusively by the Raw MCP / Ablation-A benchmark
CREATE TABLE IF NOT EXISTS baseline_shared_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    compartment TEXT NOT NULL,
    trust_state TEXT NOT NULL,
    memory_key TEXT NOT NULL,
    content TEXT NOT NULL,
    provenance TEXT NOT NULL,
    created_by TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (compartment, trust_state, memory_key)
);
GRANT SELECT, INSERT, UPDATE, DELETE ON baseline_shared_memory TO mcp_proxy_service;
