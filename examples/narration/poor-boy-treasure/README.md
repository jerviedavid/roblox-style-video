# Poor Boy's Treasure — narration-led sample

## Generate a new English take

From the repository or installed skill root, activate a Python environment with
`chatterbox-tts` and `soundfile` (tested with Python 3.12, Chatterbox 0.1.7 and CUDA).
The model uses CUDA when available, otherwise CPU. First use may download model weights;
with cached weights set `$env:HF_HUB_OFFLINE='1'` to require offline operation.

```powershell
python scripts\generate_narration.py --spec examples\narration\poor-boy-treasure\episode.json --out-dir out\take1
node scripts\render_preview.mjs --spec out\take1\episode.json --out-dir out\take1\video --quality draft
```

Edit `narration.timeline.json` segment text or supply an inline `narration.segments`
array instead, e.g. `[{"sceneId":"map","text":"A map!","emphasis":["map"]}]`.
Use short phrases. Each is generated separately. Old timestamps and word data are
discarded. A fresh directory receives `episode.json`, `narration.wav` and a
`synthesized-clips` timeline measured from PCM frame offsets, including any silence.
Review the take for pronunciation. These boundaries are not word alignment.

The default reference is `assets/library/narration_voice/chipmunk.wav`. Use
`narration.voiceReference` for another authorized recording relative to the episode.
Optional `narration.chatterbox` settings: `temperature` (0.1–2), `exaggeration` and
`cfg_weight` (0–1). Only the English model is supported by this generator.

With `narration.pacing` set to `fast`, `balanced` or `cinematic`, each segment
selects a shot by `sceneId` in narration order. Unreferenced shots are omitted.
Long emphasized beats with camera subjects can add one reframed cut at 60% of
the scene (thresholds 2.4, 3.9 or 6 seconds). This is a visual choice, not a
word timestamp. Remove `pacing` to retain the authored shot list and relative durations.

## Import a recording instead

Add your own
voice recording at `audio/narration.wav`. By default this example intentionally uses only the
first 18 seconds of a longer recording (`narration.trimToTimeline: true`); the WAV itself is not
modified.

The supplied timing file is an 18-second edit guide. If you want to use the whole recording,
set `trimToTimeline` to `false` and update `duration`, the segment timestamps, and
`shots[].durationSec` so the visual beats follow the recording. Keep every segment within the
audio duration and in chronological order. Emphasis phrases are optional.

From the repository root:

```powershell
node scripts/render_preview.mjs --spec examples/narration/poor-boy-treasure/episode.json --out-dir examples/narration/poor-boy-treasure/output --quality draft
```

For the earlier 4K/60-fps delivery profile, add `--fps 60 --resolution 4k --quality ultra`.
The 4K output is upscaled from the renderer's source plates, not native 4K detail. Rendering
requires FFmpeg/FFprobe and a valid narration recording at the configured path.

Narration captions use the timeline's phrase timestamps directly. This example deliberately
does not provide word timestamps, so captions display as phrases rather than pretending to be
word-aligned. Narration is a separate audio bus; it is not character dialogue and does not
trigger actor lip-sync or dialogue bubbles.
