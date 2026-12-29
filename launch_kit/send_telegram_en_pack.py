#!/usr/bin/env python3
"""
Deliver the 100% English Human MCP v1.0.1 launch pack to Ahmed's Telegram.
"""

import json
import subprocess
from pathlib import Path

CFG_PATH = Path("/Users/ahmedissamramadan/.gemini/antigravity/scratch/tools/hubs/telegram_hub/config.json")
KIT_DIR = Path(__file__).resolve().parent


def tg_call(token: str, method: str, fields: dict, file_field: str = None, file_path: Path = None):
    url = f"https://api.telegram.org/bot{token}/{method}"
    cmd = ["curl", "-sS", "-X", "POST", url]
    for k, v in fields.items():
        cmd.extend(["-F", f"{k}={v}"])
    if file_field and file_path:
        cmd.extend(["-F", f"{file_field}=@{file_path}"])
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def main(linkedin_url: str):
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    token = cfg["bot_token"]
    chat_id = str(cfg["default_chat_id"])

    summary = (
        "Human MCP v1.0.1 - English Launch Pack Live\n\n"
        f"LinkedIn English PDF Carousel (LIVE):\n{linkedin_url}\n\n"
        "GitHub Repo (MIT):\nhttps://github.com/ahmedissamramadan/human-mcp\n\n"
        "Zenodo DOI:\nhttps://doi.org/10.5281/zenodo.25765127\n\n"
        "ORCID:\nhttps://orcid.org/0009-0009-9839-1612"
    )
    assert "\u2014" not in summary

    out = {
        "summary": tg_call(token, "sendMessage", {"chat_id": chat_id, "text": summary}).get("ok"),
        "carousel_en_pdf": tg_call(
            token, "sendDocument",
            {"chat_id": chat_id, "caption": "Human MCP v1.0.1 English Carousel PDF (8 slides, 1080x1350)"},
            "document", KIT_DIR / "Human_MCP_Carousel_EN_1080x1350.pdf"
        ).get("ok"),
        "story_en_png": tg_call(
            token, "sendPhoto",
            {"chat_id": chat_id, "caption": "Human MCP v1.0.1 English Story Card (1080x1920)"},
            "photo", KIT_DIR / "Human_MCP_Story_EN_1080x1920.png"
        ).get("ok"),
        "reel_en_mp4": tg_call(
            token, "sendVideo",
            {"chat_id": chat_id, "caption": "Human MCP v1.0.1 English Launch Reel (1080x1920 MP4)"},
            "video", KIT_DIR / "Human_MCP_Launch_Reel_EN_1080x1920.mp4"
        ).get("ok"),
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    import sys
    main(sys.argv[1])
