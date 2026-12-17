"""Generate an English Chatterbox recording and a separate renderable episode."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

DEFAULT_REFERENCE = Path(__file__).resolve().parents[1] / "assets/library/narration_voice/chipmunk.wav"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_script(spec, base):
    config = spec.get("narration", {})
    if config.get("enabled") is not True or config.get("language", "en") != "en":
        raise ValueError("Chatterbox requires narration.enabled=true and language en")
    source = config.get("segments")
    if source is None and config.get("timeline"):
        source = read_json(base / config["timeline"]).get("segments")
    if not isinstance(source, list) or not source:
        raise ValueError("Provide narration.segments or a timeline with non-empty segments")
    segments = []
    for index, item in enumerate(source, 1):
        if not isinstance(item, dict) or not isinstance(item.get("text"), str) or not item["text"].strip():
            raise ValueError(f"Segment {index} needs non-empty text")
        emphasis = item.get("emphasis", [])
        if not isinstance(emphasis, list) or any(not isinstance(t, str) or not t.strip() for t in emphasis):
            raise ValueError(f"Invalid emphasis in segment {index}")
        # Never carry alignment data from another recording into a new performance.
        segment = {k: item[k] for k in ("id", "sceneId", "text", "emphasis") if k in item}
        segment["type"] = "narration"
        segments.append(segment)
    reference = (base / config["voiceReference"]).resolve() if "voiceReference" in config else DEFAULT_REFERENCE
    if not reference.is_file():
        raise FileNotFoundError(f"Missing narration voice reference: {reference}")
    return segments, reference


def synthesize(target, segments, reference, settings):
    import soundfile as sf
    import torch
    from chatterbox.tts import ChatterboxTTS

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = ChatterboxTTS.from_pretrained(device=device)
    model.prepare_conditionals(str(reference), exaggeration=settings.get("exaggeration", 0.5))
    with sf.SoundFile(target, "x", samplerate=model.sr, channels=1, subtype="PCM_16") as audio:
        for index, segment in enumerate(segments, 1):
            samples = model.generate(segment["text"], **settings).squeeze(0)
            if samples.ndim != 1 or not samples.numel() or not torch.isfinite(samples).all() or samples.abs().max() < 0.0001:
                raise ValueError(f"Invalid or silent Chatterbox audio for segment {index}")
            segment["start"] = audio.tell() / model.sr
            audio.write(samples.cpu().numpy())
            segment["end"] = audio.tell() / model.sr
    return segments[-1]["end"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True, help="New directory; existing paths are refused")
    args = parser.parse_args()
    base = args.spec.resolve().parent
    spec = read_json(args.spec)
    config = spec.get("narration", {})
    segments, reference = read_script(spec, base)
    settings = config.get("chatterbox", {})
    limits = {"exaggeration": (0, 1), "cfg_weight": (0, 1), "temperature": (0.1, 2)}
    if not isinstance(settings, dict):
        parser.error("narration.chatterbox must be an object")
    for key, value in settings.items():
        if key not in limits or type(value) not in (float, int) or not limits[key][0] <= value <= limits[key][1]:
            parser.error(f"Unsupported narration.chatterbox setting: {key}={value}")
    if args.out_dir.exists():
        parser.error(f"Choose a new output directory: {args.out_dir}")
    args.out_dir.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out_dir.parent) as tmp:
        stage = Path(tmp) / "project"
        stage.mkdir()
        duration = synthesize(stage / "narration.wav", segments, reference, settings)
        audio = dict(path="narration.wav", provider="chatterbox", voice=reference.stem, language="en")
        timeline = dict(version="1.0", duration=duration, timingSource="synthesized-clips",
                        audio=audio, segments=segments)
        config.pop("segments", None)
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
        stage.rename(args.out_dir)
    print(f"Generated {len(segments)} phrases, {duration:.3f}s: {args.out_dir / 'episode.json'}")


if __name__ == "__main__":
    main()
