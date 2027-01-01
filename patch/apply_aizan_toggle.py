import os, sys
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else "telegram-src")
api_id = os.environ.get("TG_API_ID", "").strip()
api_hash = os.environ.get("TG_API_HASH", "").strip()
if not api_id or not api_hash:
    raise SystemExit("Missing TG_API_ID or TG_API_HASH")

for bg in src.rglob("BuildVars.java"):
    text = bg.read_text(encoding="utf-8", errors="replace")
    updated = text.replace('APP_NAME = "Telegram"', 'APP_NAME = "Aizan Telegram"')
    if updated != text:
        bg.write_text(updated, encoding="utf-8")

print(f"Patched {src} successfully")
