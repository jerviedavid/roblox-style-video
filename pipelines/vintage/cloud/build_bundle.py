"""Build the portable ZIP from the original bundled Vintage plugin."""

import zipfile
from pathlib import Path, PurePosixPath


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "skills" / "dskills" / "dskills1" / "2D-Vintage-Animation.plugin"
LOCK = HERE / "package-lock.json"
OUTPUT = ROOT / "pipelines" / "vintage" / "vintage-claude-upload.zip"
KIT = "skills/2d-vintage-animation/kit/"
SHARED = ("tts.py", "words.py", "captions.py", "srt.py", "thumbnail.mjs",
          "sheet.py", "align.py", "paper.py", "textures.py")
AUDIO = ("dsp.py", "instruments.py", "mix.py")


def add(bundle, name, data):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError(f"Unsafe bundle path: {name}")
    entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    entry.compress_type = zipfile.ZIP_DEFLATED
    entry.external_attr = 0o644 << 16
    bundle.writestr(entry, data)


def main():
    if not SOURCE.is_file() or not LOCK.is_file():
        raise FileNotFoundError("Vintage plugin and package-lock.json are required")
    with zipfile.ZipFile(SOURCE) as source, zipfile.ZipFile(OUTPUT, "w") as bundle:
        for item in sorted(source.infolist(), key=lambda entry: entry.filename):
            path = item.filename
            if item.is_dir():
                continue
            if path.startswith(KIT):
                relative = path.removeprefix(KIT)
                if relative:
                    add(bundle, f"vintage-claude/{relative}", source.read(item))
            elif path.startswith("tools/"):
                name = path.removeprefix("tools/")
                if name in SHARED:
                    add(bundle, f"vintage-claude/tools/{name}", source.read(item))
                elif name in AUDIO:
                    add(bundle, f"vintage-claude/audio/{name}", source.read(item))
                elif name in ("STANDARDS.md", "requirements.txt"):
                    add(bundle, f"vintage-claude/tools/{name}", source.read(item))
            elif path in ("LICENSE", "licenses/THIRD-PARTY.md"):
                add(bundle, f"vintage-claude/{path}", source.read(item))
        add(bundle, "vintage-claude/package-lock.json", LOCK.read_bytes())
        for name in ("runner.py", "CLAUDE_INSTRUCTIONS.md"):
            add(bundle, f"vintage-claude/{name}", (HERE / name).read_bytes())
        story_intelligence = HERE.parent / "story_intelligence"
        for path in sorted(story_intelligence.rglob("*")):
            if path.is_file() and path.suffix in (".py", ".json", ".md"):
                relative = path.relative_to(story_intelligence).as_posix()
                add(bundle, f"vintage-claude/story_intelligence/{relative}", path.read_bytes())
    print(f"Upload this ZIP to Claude.ai: {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
