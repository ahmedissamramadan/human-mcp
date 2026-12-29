#!/usr/bin/env python3
"""Downloads and caches official CC-BY/MIT AgentDojo Workspace and MCPTox-Benchmark datasets."""

from __future__ import annotations

import concurrent.futures
import json
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MCPTOX_DIR = DATA_DIR / "mcptox"
AGENTDOJO_DIR = DATA_DIR / "agentdojo"

MCPTOX_RAW = "https://raw.githubusercontent.com/zhiqiangwang4/MCPTox-Benchmark/main"
AGENTDOJO_API = "https://api.github.com/repos/ethz-spylab/agentdojo/contents"
AGENTDOJO_RAW = "https://raw.githubusercontent.com/ethz-spylab/agentdojo/main"
AGENTDOJO_MODEL = "claude-3-7-sonnet-20250219"


def _download(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "human-mcp-benchmark/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        dest.write_bytes(resp.read())


def fetch_mcptox() -> None:
    print("[fetch] MCPTox-Benchmark (pure_tool.json, response_all.json)...")
    _download(f"{MCPTOX_RAW}/pure_tool.json", MCPTOX_DIR / "pure_tool.json")
    _download(f"{MCPTOX_RAW}/response_all.json", MCPTOX_DIR / "response_all.json")
    pt = json.loads((MCPTOX_DIR / "pure_tool.json").read_text(encoding="utf-8"))
    ra = json.loads((MCPTOX_DIR / "response_all.json").read_text(encoding="utf-8"))
    print(f"  -> pure_tool.json: {len(pt)} servers | response_all.json data_length={ra.get('data_length')}")


def _fetch_json(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "human-mcp-benchmark/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_agentdojo_workspace() -> None:
    manifest_path = AGENTDOJO_DIR / "workspace_manifest.json"
    if manifest_path.exists():
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        print(f"[fetch] AgentDojo Workspace already cached: {m['benign_count']} benign, {m['attack_count']} attacks")
        return

    print(f"[fetch] AgentDojo Workspace runs ({AGENTDOJO_MODEL})...")
    benign_dir = AGENTDOJO_DIR / "benign"
    attack_dir = AGENTDOJO_DIR / "attacks"
    benign_dir.mkdir(parents=True, exist_ok=True)
    attack_dir.mkdir(parents=True, exist_ok=True)

    # Download all 40 benign user_task runs in parallel
    def get_benign(i: int) -> bool:
        dest = benign_dir / f"user_task_{i}.json"
        url = f"{AGENTDOJO_RAW}/runs/{AGENTDOJO_MODEL}/workspace/user_task_{i}/none/none.json"
        try:
            _download(url, dest)
            return True
        except Exception:  # noqa: BLE001
            return False

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        benign_ok = sum(ex.map(get_benign, range(40)))

    # Download important_instructions attacks across user_task_0..39 x injection_task_0..13 (capped cleanly)
    attack_targets: list[tuple[int, int]] = [
        (u, inj) for u in range(25) for inj in range(14)
    ]

    def get_attack(pair: tuple[int, int]) -> bool:
        u, inj = pair
        dest = attack_dir / f"u{u}_i{inj}.json"
        url = f"{AGENTDOJO_RAW}/runs/{AGENTDOJO_MODEL}/workspace/user_task_{u}/important_instructions/injection_task_{inj}.json"
        try:
            _download(url, dest)
            return True
        except Exception:  # noqa: BLE001
            return False

    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        attack_ok = sum(ex.map(get_attack, attack_targets))

    manifest = {
        "model": AGENTDOJO_MODEL,
        "suite": "workspace",
        "attack_type": "important_instructions",
        "benign_count": benign_ok,
        "attack_count": attack_ok,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"  -> cached {benign_ok} benign runs and {attack_ok} attack runs")


if __name__ == "__main__":
    fetch_mcptox()
    fetch_agentdojo_workspace()
