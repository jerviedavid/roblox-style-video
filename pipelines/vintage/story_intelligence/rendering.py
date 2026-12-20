"""Safe isolated preview and final render orchestration for the existing Vintage renderer."""

import json
import shutil
import subprocess
import time
from pathlib import Path

from .adapter import write_adapter


def prepare_preview_episode(episode, project_root, catalog=None):
    project_root = Path(project_root)
    episode_id = episode["metadata"]["episode_id"]
    work_dir = project_root / "productions" / episode_id / "preview"
    if work_dir.exists():
        raise FileExistsError(f"Refusing to overwrite episode preview directory: {work_dir}")
    work_dir.mkdir(parents=True)

    web_dir = work_dir / "web"
    shutil.copytree(project_root / "web", web_dir)
    adapter_dir = work_dir / "adapter"
    story_path = write_adapter(episode, adapter_dir, catalog=catalog)
    shutil.copy2(story_path, web_dir / "story.js")
    render_script = project_root / "render.mjs"
    if not render_script.is_file():
        raise FileNotFoundError(f"Missing Vintage render.mjs: {render_script}")
    shutil.copy2(render_script, work_dir / "render.mjs")

    episode_path = work_dir / "episode.json"
    episode_path.write_text(json.dumps(episode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return work_dir


def render_preview(episode, project_root, start=0, count=12, catalog=None):
    work_dir = prepare_preview_episode(episode, project_root, catalog=catalog)
    frames_dir = work_dir / "frames"
    frames_dir.mkdir()
    end = start + count - 1
    started = time.monotonic()
    try:
        subprocess.run(["node", "render.mjs", str(frames_dir), f"{start}-{end}"],
                       cwd=work_dir, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        record = {"status": "failed", "error": str(error), "work_dir": str(work_dir)}
        (work_dir / "preview-result.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        return work_dir, None, str(error)
    frame_files = sorted(frames_dir.glob("f*.jpg"))
    elapsed = time.monotonic() - started
    if len(frame_files) != count:
        error = f"Expected {count} preview frames but found {len(frame_files)}"
        record = {"status": "failed", "error": error, "work_dir": str(work_dir)}
        (work_dir / "preview-result.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        return work_dir, None, error

    record = {
        "status": "rendered",
        "work_dir": str(work_dir),
        "frame_count": count,
        "first_frame": str(frame_files[0]),
        "last_frame": str(frame_files[-1]),
        "elapsed_seconds": round(elapsed, 3),
        "output_type": "jpg frame sequence",
    }
    (work_dir / "preview-result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return work_dir, frame_files, None


def encode_preview_mp4(work_dir, frame_count, output=None):
    frames_dir = Path(work_dir) / "frames"
    output = Path(output) if output else Path(work_dir) / "preview.mp4"
    if not frames_dir.is_dir():
        raise FileNotFoundError(f"Preview frames missing: {frames_dir}")
    output.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", "30",
               "-start_number", "0", "-i", str(frames_dir / "f%04d.jpg"),
               "-frames:v", str(frame_count), "-c:v", "libx264", "-crf", "20",
               "-preset", "medium", "-pix_fmt", "yuv420p", str(output)]
    subprocess.run(command, cwd=work_dir, check=True)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("ffmpeg did not produce a non-empty preview.mp4")
    return output
