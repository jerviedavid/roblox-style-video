"""Generate a Chatterbox recording and a separate renderable episode."""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

DEFAULT_REFERENCE = Path(__file__).resolve().parents[1] / "assets" / "library" / "narration_voice" / "chipmunk.wav"
SETTING_LIMITS = {
    "exaggeration": (0, 1), "cfg_weight": (0, 1), "temperature": (0.1, 2),
    "repetition_penalty": (1, 2), "min_p": (0, 1), "top_p": (0.01, 1),
}
SETTING_DEFAULTS = {
    "exaggeration": 0.5, "cfg_weight": 0.5, "temperature": 0.8,
    "repetition_penalty": 1.2, "min_p": 0.05, "top_p": 1.0,
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def number(value, lower, upper, label):
    if type(value) not in (int, float) or not math.isfinite(value) or not lower <= value <= upper:
        raise ValueError(f"{label} must be a number from {lower} to {upper}")
    return value


def read_script(spec, base, preview=False):
    config = spec.get("narration", {})
    if not isinstance(config, dict) or config.get("enabled") is not True or config.get("language", "en") != "en":
        raise ValueError("Chatterbox requires narration.enabled=true and language en")
    if config.get("provider", "chatterbox") != "chatterbox":
        raise ValueError("This generator only supports provider chatterbox")
    if config.get("voiceId", "chipmunk") != "chipmunk" and "voiceReference" not in config:
        raise ValueError("Unknown voiceId; use chipmunk or supply voiceReference")
    source = config.get("segments")
    if not preview and source is None and config.get("timeline"):
        source = read_json(base / config["timeline"]).get("segments")
    if not preview and (not isinstance(source, list) or not source):
        raise ValueError("Provide narration.segments or a timeline with non-empty segments")
    segments, ids = [], set()
    for index, item in enumerate([] if preview else source, 1):
        if not isinstance(item, dict) or not isinstance(item.get("text"), str) or not item["text"].strip():
            raise ValueError(f"Segment {index} needs non-empty text")
        segment_id = item.get("id", f"narration_{index:03d}")
        if not isinstance(segment_id, str) or not segment_id.strip() or segment_id in ids:
            raise ValueError(f"Segment {index} needs a unique non-empty id")
        ids.add(segment_id)
        emphasis = item.get("emphasis", [])
        if not isinstance(emphasis, list) or any(not isinstance(t, str) or not t.strip() for t in emphasis):
            raise ValueError(f"Invalid emphasis in segment {index}")
        if "emotion" in item and (not isinstance(item["emotion"], str) or not item["emotion"].strip()):
            raise ValueError(f"Invalid emotion in segment {index}")
        pause = number(item.get("pauseAfterMs", 0), 0, 60000, f"Segment {index} pauseAfterMs")
        segment = {k: item[k] for k in ("sceneId", "text", "emphasis", "emotion") if k in item}
        segment.update(id=segment_id, type="narration", pauseAfterMs=pause)
        segments.append(segment)
    reference = (base / config["voiceReference"]).resolve() if "voiceReference" in config else DEFAULT_REFERENCE
    if not reference.is_file():
        raise FileNotFoundError(f"Missing narration voice reference: {reference}")
    return segments, reference


def read_settings(config):
    supplied = config.get("chatterbox", {})
    if not isinstance(supplied, dict):
        raise ValueError("narration.chatterbox must be an object")
    for key, value in supplied.items():
        if key not in SETTING_LIMITS:
            raise ValueError(f"Unsupported narration.chatterbox setting: {key}")
        number(value, *SETTING_LIMITS[key], f"narration.chatterbox.{key}")
    settings = {**SETTING_DEFAULTS, **supplied}
    speed = number(config.get("speed", 1), 0.5, 2, "narration.speed")
    return settings, speed


def resolve_model():
    from importlib.metadata import version
    from huggingface_hub import hf_hub_download
    from chatterbox.tts import REPO_ID

    files = ("ve.safetensors", "t3_cfg.safetensors", "s3gen.safetensors", "tokenizer.json", "conds.pt")
    first = Path(hf_hub_download(repo_id=REPO_ID, filename=files[0]))
    revision = first.parent.name
    if first.parent.parent.name != "snapshots":
        raise RuntimeError(f"Cannot identify Chatterbox model revision from {first}")
    for name in files[1:]:
        hf_hub_download(repo_id=REPO_ID, filename=name, revision=revision)
    return first.parent, f"{REPO_ID}@{revision}/chatterbox-tts={version('chatterbox-tts')}"


def cache_key(segment, reference_hash, model_version, settings):
    payload = {"id": segment["id"], "text": segment["text"], "reference": reference_hash, "model": model_version,
               "settings": settings, "format": 1}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def synthesize_clip(target, text, reference, settings, model_dir, state):
    import soundfile as sf
    import torch
    from chatterbox.tts import ChatterboxTTS

    if not state:
        torch.set_num_threads(min(8, os.cpu_count() or 1))
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = ChatterboxTTS.from_local(model_dir, device=device)
        model.prepare_conditionals(str(reference), exaggeration=settings["exaggeration"])
        state.append(model)
    model = state[0]
    samples = model.generate(text, **settings).squeeze(0)
    if samples.ndim != 1 or not samples.numel() or not torch.isfinite(samples).all() or samples.abs().max() < 0.0001:
        raise ValueError("Invalid or silent Chatterbox audio")
    sf.write(target, samples.cpu().numpy(), model.sr, subtype="PCM_16")


def assemble(target, segments, reference, settings, speed, cache_dir, model_dir, model_version,
             selected=None, synthesizer=synthesize_clip):
    import soundfile as sf
    import numpy as np

    if selected is not None and selected not in {segment["id"] for segment in segments}:
        raise ValueError(f"Unknown segment id: {selected}")
    reference_hash = hashlib.sha256(reference.read_bytes()).hexdigest()
    entries = [(segment, cache_dir / (cache_key(segment, reference_hash, model_version, settings) + ".wav"))
               for segment in segments]
    missing = [segment["id"] for segment, clip in entries if not clip.is_file() and segment["id"] != selected]
    if selected is not None and missing:
        raise ValueError(f"Cannot regenerate one segment: other segments have no matching cache: {', '.join(missing)}")
    cache_dir.mkdir(parents=True, exist_ok=True)
    state = []
    with TemporaryDirectory(dir=target.parent) as tmp, TemporaryDirectory(dir=cache_dir) as cache_tmp:
        tmp, cache_tmp = Path(tmp), Path(cache_tmp)
        with sf.SoundFile(target, "x", samplerate=24000, channels=1, subtype="PCM_16") as output:
            for index, (segment, clip) in enumerate(entries):
                if not clip.is_file() or segment["id"] == selected:
                    generated = cache_tmp / f"generated-{index}.wav"
                    synthesizer(generated, segment["text"], reference, settings, model_dir, state)
                    info = sf.info(generated)
                    if info.samplerate != output.samplerate or info.channels != 1 or info.frames == 0:
                        raise ValueError(f"Invalid synthesized audio for segment {segment['id']}")
                    os.replace(generated, clip)
                processed = clip
                if speed != 1:
                    processed = tmp / f"tempo-{index}.wav"
                    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(clip),
                                    "-filter:a", f"atempo={speed}", "-c:a", "pcm_s16le", str(processed)],
                                   check=True)
                samples, rate = sf.read(processed, dtype="float32")
                if rate != output.samplerate or samples.ndim != 1 or not samples.size or not np.isfinite(samples).all() or np.max(np.abs(samples)) < 0.0001:
                    raise ValueError(f"Invalid or silent cached audio for segment {segment['id']}")
                segment["start"] = output.tell() / rate
                output.write(samples)
                segment["end"] = output.tell() / rate
                pause_frames = round(segment["pauseAfterMs"] * rate / 1000)
                if pause_frames:
                    output.write(np.zeros(pause_frames, dtype="float32"))
            return output.tell() / output.samplerate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True, help="New directory; existing paths are refused")
    parser.add_argument("--cache-dir", type=Path, help="Shared synthesis cache (default: .narration-cache beside output)")
    parser.add_argument("--segment", help="Regenerate this segment ID; all other clips must already be cached")
    parser.add_argument("--preview", nargs="?", const="Hello! This is a preview of my narration voice.",
                        help="Generate a short preview instead of an episode; optionally provide the sentence")
    args = parser.parse_args()
    if args.preview is not None and args.segment:
        parser.error("--preview and --segment cannot be combined")
    base = args.spec.resolve().parent
    spec = read_json(args.spec)
    config = spec.get("narration", {})
    segments, reference = read_script(spec, base, preview=args.preview is not None)
    settings, speed = read_settings(config)
    if args.preview is not None:
        if not args.preview.strip():
            parser.error("Preview text must not be empty")
        segments = [dict(id="preview", type="narration", text=args.preview, pauseAfterMs=0)]
    out_dir = args.out_dir.resolve()
    if out_dir.exists():
        parser.error(f"Choose a new output directory: {out_dir}")
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    cache_dir = args.cache_dir.resolve() if args.cache_dir else out_dir.parent / ".narration-cache"
    model_dir, model_version = resolve_model()
    with TemporaryDirectory(dir=out_dir.parent) as tmp:
        stage = Path(tmp) / "project"
        stage.mkdir()
        duration = assemble(stage / "narration.wav", segments, reference, settings, speed, cache_dir,
                            model_dir, model_version, selected=args.segment)
        if args.preview is None:
            audio = dict(path="narration.wav", provider="chatterbox", voice=reference.stem, language="en")
            timeline = dict(version="1.0", duration=duration, timingSource="synthesized-clips",
                            audio=audio, segments=segments)
            if "voiceReference" in config:
                config["voiceReference"] = str(reference)
            config.update(audio=audio["path"], timeline="narration.timeline.json",
                          trimToTimeline=False, voice=reference.stem, language="en")
            spec["durationSeconds"] = duration
            if spec.get("audio", {}).get("music"):
                spec["audio"]["music"] = str(base / spec["audio"]["music"])
            for shot in spec.get("shots", []):
                for line in shot.get("dialogue", []):
                    if isinstance(line, dict) and line.get("audio"):
                        line["audio"] = str(base / line["audio"])
            for name, data in [(config["timeline"], timeline), ("episode.json", spec)]:
                (stage / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        stage.rename(out_dir)
    print(f"Generated {len(segments)} phrases, {duration:.3f}s: {out_dir / 'narration.wav'}")


if __name__ == "__main__":
    main()
