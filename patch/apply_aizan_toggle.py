import os
import re
import subprocess
import sys
from pathlib import Path


def patch_settings_gradle(settings_path: Path) -> None:
    if not settings_path.exists():
        return

    lines = settings_path.read_text(encoding="utf-8", errors="replace").splitlines()
    filtered = []
    skip_depth = 0

    for line in lines:
        stripped = line.strip()
        if skip_depth > 0:
            skip_depth += line.count("{") - line.count("}")
            continue
        if "build-logic-settings" in line or "gradlebuild.media3-settings-logic" in line:
            if "{" in line and "}" not in line:
                skip_depth = line.count("{") - line.count("}")
            continue
        if "includeMedia3" in stripped:
            continue
        filtered.append(line)

    updated = "\n".join(filtered)
    if "ext.includeMedia3" not in updated and "void includeMedia3" not in updated:
        updated += "\n\next.includeMedia3 = { -> }\n"

    settings_path.write_text(updated, encoding="utf-8")


def strip_missing_media3_ffmpeg(src: Path) -> None:
    patterns = [
        re.compile(r'^.*media3-decoder-ffmpeg.*$', re.MULTILINE),
        re.compile(r'^.*androidx\.media3:media3-decoder-ffmpeg.*$', re.MULTILINE),
    ]
    for gradle_file in list(src.rglob("*.gradle")) + list(src.rglob("*.gradle.kts")):
        content = gradle_file.read_text(encoding="utf-8", errors="replace")
        updated = content
        for pat in patterns:
            updated = pat.sub("", updated)
        if updated != content:
            gradle_file.write_text(updated, encoding="utf-8")


def patch_build_vars(src: Path) -> None:
    for build_vars in src.rglob("BuildVars.java"):
        content = build_vars.read_text(encoding="utf-8", errors="replace")
        updated = re.sub(
            r'(APP_NAME\s*=\s*)"[^"]*"',
            r'\1"Aizan Telegram"',
            content,
        )
        if updated != content:
            build_vars.write_text(updated, encoding="utf-8")


def main() -> None:
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "telegram-src")
    if not src.exists():
        raise SystemExit(f"Source directory not found: {src}")

    api_id = os.environ.get("TG_API_ID", "").strip()
    api_hash = os.environ.get("TG_API_HASH", "").strip()
    if not api_id or not api_hash:
        raise SystemExit("Missing TG_API_ID or TG_API_HASH")

    if (src / ".git").exists():
        subprocess.run(
            [
                "git",
                "-C",
                str(src),
                "submodule",
                "update",
                "--init",
                "--recursive",
                "--depth",
                "1",
            ],
            check=False,
        )

    patch_settings_gradle(src / "settings.gradle")
    strip_missing_media3_ffmpeg(src)
    patch_build_vars(src)
    print(f"Patched {src} successfully")


if __name__ == "__main__":
    main()
