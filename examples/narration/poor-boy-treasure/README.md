# Poor Boy's Treasure — narration-led sample

## Generate a new English take

From the repository or installed skill root, activate a Python environment with
`chatterbox-tts`, `soundfile`, NumPy and FFmpeg (tested with Python 3.12, Chatterbox 0.1.7 and CUDA).
The model uses CUDA when available, otherwise CPU. First use may download model weights;
with cached weights set `$env:HF_HUB_OFFLINE='1'` to require offline operation.

```powershell
python scripts\generate_narration.py --spec examples\narration\poor-boy-treasure\episode.json --out-dir out\take1
node scripts\render_preview.mjs --spec out\take1\episode.json --out-dir out\take1\video --quality draft
```

Edit `narration.segments` in `episode.json`; it is the primary source of narration text.
Use short phrases and stable, unique `id` values. If `segments` is absent, the generator
still reads segment text from the configured timeline for existing projects. Old timestamps
and word data are discarded. A fresh directory receives `episode.json`, `narration.wav`
and an output `synthesized-clips` timeline measured from final PCM frame offsets. Segment
ends mark the end of speech; `pauseAfterMs` inserts real silence after that segment, including
the last one, and is reflected in the next start and overall duration. These boundaries are
not word alignment. Review the take for pronunciation and artifacts.

The default reference is `assets/library/narration_voice/chipmunk.wav`. Use
`narration.voiceReference` for another authorized recording relative to the episode.
`voiceId: "chipmunk"` selects that default; `voiceReference` selects a custom authorized
reference relative to the source episode. Only the English model is supported.

The installed Chatterbox 0.1.7 English API has no native speed argument. `speed` from
0.5 to 2 (default 1) applies FFmpeg `atempo` to each synthesized clip, preserving pitch
instead of changing sample rate. Extreme values may introduce artifacts; listen to the result.
`emotion` is retained as metadata, not applied as a named emotion. `emphasis` affects
optional visual cuts, not the spoken delivery.

The validated `narration.chatterbox` inference settings are:

| Setting | Default | Accepted range | Purpose |
| --- | --- | --- | --- |
| `exaggeration` | 0.5 | 0–1 | Strength of expressiveness conditioning |
| `cfg_weight` | 0.5 | 0–1 | Classifier-free guidance weight |
| `temperature` | 0.8 | 0.1–2 | Sampling randomness |
| `repetition_penalty` | 1.2 | 1–2 | Penalizes repeated tokens |
| `min_p` | 0.05 | 0–1 | Minimum-probability sampling filter |
| `top_p` | 1.0 | 0.01–1 | Nucleus sampling filter |

These are validated application ranges, not claims about the model's training limits.
The reference recording supplies voice conditioning; none of these settings guarantees
similarity or stability. There is no separate quality or named-emotion control.

To preview the same voice and settings without modifying the reference:

```powershell
python scripts\generate_narration.py --spec examples\narration\poor-boy-treasure\episode.json --out-dir out\voice-preview --preview "A short test sentence."
```

Each raw phrase is cached in `.narration-cache` beside the output directory; use `--cache-dir`
to share a different cache. Entries depend on the segment ID, text, reference file contents,
model revision, Chatterbox package version and inference settings. Speed, pauses, scene ID,
emotion and emphasis are applied after synthesis or retained as metadata, so changing them
does not regenerate speech. After a full take, regenerate one changed or unchanged phrase:

```powershell
python scripts\generate_narration.py --spec examples\narration\poor-boy-treasure\episode.json --out-dir out\take2 --segment village
```

Other segments must have matching cached clips; otherwise the command fails instead of
silently synthesizing them. Use a new output directory and the same cache for every take.
The generated timeline is an output; edit the original episode for subsequent takes.

In a repository checkout, run deterministic pipeline tests in the same environment with
`python -m unittest discover -s tests -p narration_tests.py -v`.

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
The renderer consumes the configured audio and timeline, not inline text. Generate a new take
after editing inline segments, or update the supplied recording and timeline together.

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
