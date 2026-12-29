#!/usr/bin/env python3
"""
Deliver the Artelligence v3.0 Midnight Violet Obsidian English media kit to Telegram.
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


def main():
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    token = cfg["bot_token"]
    chat_id = str(cfg["default_chat_id"])

    out = {
        "summary": tg_call(
            token, "sendMessage",
            {
                "chat_id": chat_id,
                "text": (
                    "Human MCP v1.0.1 - Artelligence v3.0 (Midnight Violet Obsidian) Media Kit\n\n"
                    "Aligned with dna/tokens.css + exact geometric A logo mark:\n"
                    "- GitHub README Banner updated: https://github.com/ahmedissamramadan/human-mcp\n"
                    "- Zenodo DOI: https://doi.org/10.5281/zenodo.25765127"
                ),
            }
        ).get("ok"),
        "hero_v3_png": tg_call(
            token, "sendPhoto",
            {"chat_id": chat_id, "caption": "Artelligence v3.0 Hero Card (1200x675) - README / X / LinkedIn"},
            "photo", KIT_DIR / "Human_MCP_Hero_EN_v3_1200x675.png"
        ).get("ok"),
        "carousel_v3_pdf": tg_call(
            token, "sendDocument",
            {"chat_id": chat_id, "caption": "Artelligence v3.0 English Carousel PDF (8 slides, 1080x1350)"},
            "document", KIT_DIR / "Human_MCP_Carousel_EN_v3_1080x1350.pdf"
        ).get("ok"),
        "story_v3_png": tg_call(
            token, "sendPhoto",
            {"chat_id": chat_id, "caption": "Artelligence v3.0 Vertical Story (1080x1920)"},
            "photo", KIT_DIR / "Human_MCP_Story_EN_v3_1080x1920.png"
        ).get("ok"),
        "reel_v3_mp4": tg_call(
            token, "sendVideo",
            {"chat_id": chat_id, "caption": "Artelligence v3.0 Launch Reel (1080x1920 MP4)"},
            "video", KIT_DIR / "Human_MCP_Launch_Reel_EN_v3_1080x1920.mp4"
        ).get("ok"),
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
