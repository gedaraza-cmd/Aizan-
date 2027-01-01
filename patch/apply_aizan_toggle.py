import os, sys
from pathlib import Path
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
api_id = os.environ.get("TG_API_ID", "").strip()
api_hash = os.environ.get("TG_API_HASH", "").strip()
bg = root / "TMessagesProj/build.gradle"
if bg.exists():
t = bg.read_text(encoding="utf-8").replace('APP_NAME = "Telegram"', 'APP_NAME = "Aizan Telegram"')
if api_id: t = t.replace("APP_ID = 0", f"APP_ID = {api_id}")
if api_hash: t = t.replace('APP_HASH = ""', f'APP_HASH = "{api_hash}"')
bg.write_text(t, encoding="utf-8")
sx = root / "TMessagesProj/src/main/res/values/strings.xml"
if sx.exists():
sx.write_text(sx.read_text(encoding="utf-8").replace(">Telegram<", ">Aizan Telegram<"), encoding="utf-8")
hd = root / "TMessagesProj/src/main/java/org/telegram/messenger/aizan"
hd.mkdir(parents=True, exist_ok=True)
(hd / "AizanAudioGain.java").write_text("package org.telegram.messenger.aizan;\npublic final class AizanAudioGain {\n  public static volatile boolean enabled = false;\n  public static volatile float gain = 1.0f;\n}\n", encoding="utf-8")
print("Patched:", root)
