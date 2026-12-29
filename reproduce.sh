#!/usr/bin/env bash
set -euo pipefail

export PATH="/opt/homebrew/opt/postgresql@17/bin:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PGDATA="$ROOT_DIR/.pgdata"
PGPORT="${HUMAN_MCP_PG_PORT:-55432}"

echo "[1/6] Ensuring local PostgreSQL 17 cluster at $PGDATA (port $PGPORT)..."
if [ ! -f "$PGDATA/PG_VERSION" ]; then
  LC_ALL=en_US.UTF-8 initdb -D "$PGDATA" -E UTF-8 --auth=trust -U human_sovereign >/dev/null
fi

if ! pg_ctl -D "$PGDATA" status >/dev/null 2>&1; then
  LC_ALL=C LANG=C pg_ctl -D "$PGDATA" -o "-p $PGPORT -k /tmp -c listen_addresses='127.0.0.1'" -l "$ROOT_DIR/.pgdata.log" start
  for _ in $(seq 1 20); do
    if pg_isready -h 127.0.0.1 -p "$PGPORT" -U human_sovereign >/dev/null 2>&1; then
      break
    fi
    sleep 0.5
  done
fi

if ! psql -h 127.0.0.1 -p "$PGPORT" -U human_sovereign -lqt | cut -d \| -f 1 | grep -qw human_mcp; then
  createdb -h 127.0.0.1 -p "$PGPORT" -U human_sovereign human_mcp
fi

psql -h 127.0.0.1 -p "$PGPORT" -U human_sovereign -d human_mcp -v ON_ERROR_STOP=1 -f "$ROOT_DIR/sql/001_rls_memory_and_evidence.sql" >/dev/null

PYTHON_BIN="${PYTHON_BIN:-.venv/bin/python}"
if [ ! -x "$PYTHON_BIN" ]; then
  PYTHON_BIN="$(command -v python3)"
fi

echo "[2/6] Running W01 baseline and optional Context-OS Ed25519 bridge checks..."
"$PYTHON_BIN" cognitive_firewall_v0_1.py --test
if [ -f "${HUMAN_MCP_CONTEXT_DB:-$ROOT_DIR/../unified-context-os/context_os.db}" ]; then
  "$PYTHON_BIN" context_os_bridge.py --test
else
  echo "  (Optional external Context-OS SQLite DB not present; skipping local bridge smoke check)"
fi

echo "[3/6] Running pytest suite (PG17 RLS, Firewall, Ed25519, MCP 2026-07-28)..."
"$PYTHON_BIN" -m pytest -v

echo "[4/6] Fetching public AgentDojo Workspace and MCPTox-Benchmark datasets (if missing)..."
"$PYTHON_BIN" benchmarks/fetch_datasets.py

echo "[5/6] Running empirical benchmarks (4 baselines + 4 ablations)..."
"$PYTHON_BIN" benchmarks/run_benchmarks.py

echo "[6/6] Compiling named preprint & double-blind PDFs via tectonic..."
(cd "$ROOT_DIR/paper" && tectonic human_mcp_sais2027.tex && tectonic human_mcp_sais2027_double_blind.tex)

echo "DONE: Human MCP v1.0 reproduced end-to-end."
