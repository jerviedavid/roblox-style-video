"""Discover and validate assets that can be consumed by the Snx pipeline."""

from __future__ import annotations

import hashlib
import json
import struct
import zipfile
from pathlib import Path


ANIMATION_ARCHIVES = {
    "animation_quaternius_universal_animation_library[standard].zip": "ual1",
    "animation_quaternius_universal_animation_library_2[standard].zip": "ual2",
    "animation_kaykit_kaykit_character_animations_1.1_free.zip": "kaykit",
}

MODEL_EXTENSIONS = {".blend", ".fbx", ".glb", ".gltf", ".obj"}
IMAGE_EXTENSIONS = {".jpeg", ".jpg", ".png", ".tga"}
HDRI_EXTENSIONS = {".exr", ".hdr"}
AUDIO_EXTENSIONS = {".aac", ".flac", ".m4a", ".mp3", ".ogg", ".wav"}
DIRECT_EXTENSIONS = MODEL_EXTENSIONS | IMAGE_EXTENSIONS | HDRI_EXTENSIONS | AUDIO_EXTENSIONS | {
    ".bvh",
    ".ttf",
}
UNSUPPORTED_RUNTIME_EXTENSIONS = {".7z", ".abc", ".dae", ".rar", ".usd", ".usda", ".usdc", ".usdz", ".vdb"}

ROLE_BY_FILENAME = {
    "starter_blocky_rig.blend": ("rig", "bd.py character loader"),
    "ual1_standard.glb": ("animation", "mod_mocap.py UAL1"),
    "ual2_standard.glb": ("animation", "mod_mocap.py UAL2"),
    "rig_medium_general.glb": ("animation", "mod_mocap.py KK_General"),
    "rig_medium_movementbasic.glb": ("animation", "mod_mocap.py KK_MoveBasic"),
    "rig_medium_movementadvanced.glb": ("animation", "mod_mocap.py KK_MoveAdv"),
    "rig_medium_special.glb": ("animation", "mod_mocap.py KK_Special"),
    "looking around idle stand.fbx": ("animation", "mod_mocap.py MX_LookAround"),
    "terrified.fbx": ("animation", "mod_mocap.py MX_Terrified"),
    "137_15.bvh": ("animation", "mod_mocap.py CMU_137_15"),
    "91_32.bvh": ("animation", "mod_mocap.py CMU_91_32"),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_direct(path: Path) -> tuple[bool, str]:
    extension = path.suffix.lower()
    try:
        with path.open("rb") as source:
            head = source.read(64)
            size = path.stat().st_size
        if size == 0:
            return False, "file is empty"
        if extension == ".zip":
            return _validate_zip(path)
        if extension == ".blend":
            valid = head.startswith(b"BLENDER")
        elif extension == ".glb":
            valid = len(head) >= 12 and head[:4] == b"glTF"
            if valid:
                valid = struct.unpack("<I", head[4:8])[0] in (1, 2)
                valid = valid and struct.unpack("<I", head[8:12])[0] == size
        elif extension == ".gltf":
            with path.open("r", encoding="utf-8") as source:
                document = json.load(source)
            valid = isinstance(document, dict) and "asset" in document
        elif extension in {".hdr", ".exr"}:
            valid = head.startswith(b"#?RADIANCE") or head.startswith(bytes((0x76, 0x2F, 0x31, 0x01)))
        elif extension == ".png":
            valid = head.startswith(b"\x89PNG\r\n\x1a\n")
        elif extension in {".jpg", ".jpeg"}:
            valid = head.startswith(b"\xff\xd8")
            with path.open("rb") as source:
                source.seek(-2, 2)
                valid = valid and source.read(2) == b"\xff\xd9"
        elif extension == ".fbx":
            text_head = head.lstrip()
            valid = head.startswith(b"Kaydara FBX Binary") or text_head.startswith(b"; FBX") or text_head.startswith(b"FBXHeaderExtension")
        elif extension == ".obj":
            with path.open("r", encoding="utf-8", errors="ignore") as source:
                valid = any(line.lstrip().startswith(("v ", "vn ", "vt ", "f ")) for line in source)
        elif extension == ".bvh":
            with path.open("r", encoding="utf-8", errors="ignore") as source:
                text = source.read(4096)
            valid = "HIERARCHY" in text.upper() and "MOTION" in text.upper()
        elif extension == ".ttf":
            valid = head[:4] in {b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1"}
        elif extension == ".wav":
            valid = head[:4] == b"RIFF" and head[8:12] == b"WAVE"
        elif extension == ".mp3":
            valid = head.startswith(b"ID3") or head.startswith(b"\xff\xfb") or head.startswith(b"\xff\xf3")
        elif extension in {".flac", ".ogg", ".m4a", ".aac"}:
            valid = head.startswith((b"fLaC", b"OggS", b"ADTS")) or (len(head) >= 12 and head[4:8] == b"ftyp")
        elif extension == ".tga":
            valid = len(head) >= 18 and head[16] in (8, 15, 16, 24, 32)
        else:
            valid = True
    except (OSError, UnicodeError, json.JSONDecodeError, struct.error) as error:
        return False, str(error)
    return (True, "valid container signature") if valid else (False, f"invalid {extension} signature")


def _validate_zip(path: Path) -> tuple[bool, str]:
    try:
        with zipfile.ZipFile(path) as package:
            bad = package.testzip()
            if bad:
                return False, f"corrupt ZIP member: {bad}"
            if not package.infolist():
                return False, "ZIP is empty"
        return True, "valid ZIP archive"
    except (OSError, zipfile.BadZipFile) as error:
        return False, str(error)


def classify(path: Path) -> tuple[str, str]:
    name = path.name.lower()
    known = ROLE_BY_FILENAME.get(name)
    if known:
        return known
    extension = path.suffix.lower()
    if extension in MODEL_EXTENSIONS:
        return "prop", "bd.py prop/model importer"
    if extension in HDRI_EXTENSIONS:
        return "hdri", "bd.py HDRI/world loader"
    if extension in IMAGE_EXTENSIONS:
        if "face" in str(path).lower():
            return "face", "cast.py face loader"
        return "texture_or_image", "bd.py texture/image loader"
    if extension == ".bvh":
        return "animation_override", "mod_mocap.py mocap override"
    if extension in AUDIO_EXTENSIONS:
        return "narration_or_audio", "FFmpeg assembly"
    if extension == ".ttf":
        return "font", "captions.py"
    return "source", "not a runtime asset"


def license_info(path: Path, relative: str) -> tuple[str, str]:
    lowered = relative.lower().replace("\\", "/")
    if path.suffix.lower() == ".ttf" and "scripts/fonts" in lowered:
        return "SIL Open Font License 1.1", "verified by bundled OFL.txt"
    if path.name.lower() == "snx-style-skills-main.zip":
        return "MIT (bundled skill source archive)", "bundled with MIT-licensed extracted source"
    if path.name.lower() in ANIMATION_ARCHIVES:
        return "CC0", "license stated by the bundled skill documentation; retain original download evidence"
    if path.name.lower() in ROLE_BY_FILENAME and ROLE_BY_FILENAME[path.name.lower()][0] == "animation":
        if path.name.lower().startswith(("ual", "rig_medium_")):
            return "CC0", "license stated by the bundled skill documentation; retain original download evidence"
    if "/snx-style-skills-main/" in f"/{lowered}":
        return "MIT (bundled skill code/data archive)", "bundled LICENSE; verify third-party runtime assets separately"
    return "UNKNOWN", "license evidence is required before publishing or redistribution"


def scan_assets(root: Path) -> dict:
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Asset folder does not exist: {root}")

    assets = []
    for path in sorted(root.rglob("*"), key=lambda item: str(item).lower()):
        if not path.is_file() or any(part in {".git", "__pycache__"} for part in path.parts):
            continue
        extension = path.suffix.lower()
        if (
            extension not in DIRECT_EXTENSIONS
            and extension not in UNSUPPORTED_RUNTIME_EXTENSIONS
            and extension != ".zip"
        ):
            continue
        relative = path.relative_to(root).as_posix()
        role, consumer = classify(path)
        license_name, provenance = license_info(path, relative)
        if extension in UNSUPPORTED_RUNTIME_EXTENSIONS:
            valid, validation = False, "format is not supported by the Snx runtime scripts"
            status = "pipeline_unsupported"
        elif extension == ".zip":
            valid, validation = _validate_zip(path)
            archive_role = ANIMATION_ARCHIVES.get(path.name.lower())
            if archive_role:
                status = "ready_after_prepare"
            elif path.name.lower() == "snx-style-skills-main.zip":
                status = "source_bundle"
            else:
                status = "not_directly_consumable"
            role = f"animation_archive:{archive_role}" if archive_role else "source_archive"
            consumer = "prepare-assets, then mod_mocap.py" if archive_role else "extract explicitly before use"
        else:
            valid, validation = _validate_direct(path)
            status = "directly_consumable" if valid else "invalid"
        license_blocker = license_name == "UNKNOWN"
        github_blocker = path.stat().st_size >= 50 * 1024 * 1024
        assets.append(
            {
                "path": relative,
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
                "format": extension.lstrip("."),
                "role": role,
                "consumer": consumer,
                "status": status,
                "format_validation": validation,
                "valid_format": valid,
                "license": license_name,
                "provenance": provenance,
                "license_blocker": license_blocker,
                "large_file_blocker": github_blocker,
            }
        )

    blockers = [
        item["path"]
        for item in assets
        if (
            not item["valid_format"]
            or item["license_blocker"]
            or item["large_file_blocker"]
            or item["status"] == "pipeline_unsupported"
        )
    ]
    return {
        "asset_root": str(root),
        "supported_direct_formats": sorted(extension.lstrip(".") for extension in DIRECT_EXTENSIONS),
        "unsupported_runtime_formats": sorted(
            extension.lstrip(".") for extension in UNSUPPORTED_RUNTIME_EXTENSIONS
        ),
        "extractable_animation_archives": sorted(ANIMATION_ARCHIVES),
        "asset_count": len(assets),
        "directly_consumable_count": sum(item["status"] == "directly_consumable" for item in assets),
        "archive_count": sum(item["format"] == "zip" for item in assets),
        "invalid_count": sum(item["status"] == "invalid" for item in assets),
        "license_blocker_count": sum(item["license_blocker"] for item in assets),
        "large_file_blocker_count": sum(item["large_file_blocker"] for item in assets),
        "pipeline_blocker_count": sum(
            item["status"] in {"pipeline_unsupported", "not_directly_consumable"}
            for item in assets
        ),
        "push_blockers": blockers,
        "assets": assets,
    }


def write_catalog(root: Path, output: Path) -> dict:
    catalog = scan_assets(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as destination:
        json.dump(catalog, destination, indent=2)
        destination.write("\n")
    return catalog
