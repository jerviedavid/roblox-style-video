"""Build the portable ZIP from the original bundled Vintage plugin."""

import zipfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "skills" / "dskills" / "dskills1" / "2D-Vintage-Animation.plugin"
LOCK = HERE / "package-lock.json"
OUTPUT = ROOT / "pipelines" / "vintage" / "vintage-claude-upload.zip"
KIT = "skills/2d-vintage-animation/kit/"
SHARED = ("tts.py", "words.py", "captions.py", "srt.py", "thumbnail.mjs",
          "sheet.py", "align.py", "paper.py", "textures.py")
AUDIO = ("dsp.py", "instruments.py", "mix.py")


def main():
    if not SOURCE.is_file() or not LOCK.is_file():
        raise FileNotFoundError("Vintage plugin and package-lock.json are required")
    with zipfile.ZipFile(SOURCE) as source, zipfile.ZipFile(
        OUTPUT, "w", compression=zipfile.ZIP_DEFLATED
    ) as bundle:
        for item in source.infolist():
            path = item.filename
            if item.is_dir():
                continue
            if path.startswith(KIT):
                relative = path.removeprefix(KIT)
                if relative:
                    bundle.writestr(f"vintage-claude/{relative}", source.read(item))
            elif path.startswith("tools/"):
                name = path.removeprefix("tools/")
                if name in SHARED:
                    bundle.writestr(f"vintage-claude/tools/{name}", source.read(item))
                elif name in AUDIO:
                    bundle.writestr(f"vintage-claude/audio/{name}", source.read(item))
                elif name in ("STANDARDS.md", "requirements.txt"):
                    bundle.writestr(f"vintage-claude/tools/{name}", source.read(item))
            elif path in ("LICENSE", "licenses/THIRD-PARTY.md"):
                bundle.writestr(f"vintage-claude/{path}", source.read(item))
        bundle.write(LOCK, "vintage-claude/package-lock.json")
        for name in ("runner.py", "CLAUDE_INSTRUCTIONS.md"):
            bundle.write(HERE / name, f"vintage-claude/{name}")
    print(f"Upload this ZIP to Claude.ai: {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
