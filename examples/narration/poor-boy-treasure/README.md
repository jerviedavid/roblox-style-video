# Poor Boy's Treasure — narration-led sample

## Story-driven production workflow

When using the `roblox-style-video` skill to create a new video, default to the bundled
chipmunk reference with Chatterbox for English narration. An explicit request for another
voice, language, recording or a silent video takes precedence. The supported Chatterbox
model is English-only; if the requested narration cannot be generated, report the blocker
and ask before substituting a voice. Never silently use a system voice.

1. **Plan the whole story.** Establish the characters and their goals, locations, actions,
   objects, emotional changes and ending. Write original beats and short narration phrases
   for that story; do not copy a previous video's plot, shot sequence or timing.
2. **Direct the visuals.** Use `scripts/director.mjs` with a screenplay or story JSON to
   create an episode and shot list. Review and adjust its camera, actor positions, props
   and transitions to match the story. Its beat-to-shot choices are partly templated:
   it does not automatically understand unrestricted prose or navigate connected locations.
3. **Generate the voice.** Add `narration.enabled: true`, `provider: "chatterbox"`,
   `voiceId: "chipmunk"`, `language: "en"` and the story's `segments` to the episode.
   Keep narration separate from `shots[].dialogue[]`. Activate the required Python
   environment and generate a take into a **new** directory:

   ```powershell
   node scripts\director.mjs --script path\to\screenplay.txt --out out\my-story\episode.json --notes out\my-story\shotlist.md --lang en
   # Add the narration configuration and segments to out\my-story\episode.json.
   python scripts\generate_narration.py --spec out\my-story\episode.json --out-dir out\my-story\take1
   ```

4. **Edit to the recording.** Read `take1/narration.timeline.json`, whose segment
   timestamps come from the synthesized audio. In `take1/episode.json`, omit
   `narration.pacing` and author `narration.visualEvents` using existing shot IDs and
   absolute audio times. Start at zero, use each shot ID at most once, and leave at least
   0.2 seconds per shot. Unreferenced shots are omitted. Cuts may fall within a phrase,
   and a shot may continue across phrases; choose them for the action, not by sentence count.
   Regeneration changes audio duration, so recalculate the events for every new take.
5. **Check continuity.** Inspect the end and start of adjacent shots for actor positions,
   travel direction, gaze and held or placed props. The director resets actor state at
   scene boundaries: explicitly stage entrances, exits and held objects, and use an authored
   transition when travel is skipped. Existing acting and camera features have limits;
   do not describe an unsupported action as rendered.
6. **Render and review.** Render a draft with the generated episode, including captions,
   score and any story-motivated effects:

   ```powershell
   node scripts\render_preview.mjs --spec out\my-story\take1\episode.json --out-dir out\my-story\take1\video --quality draft
   ```

   Check the MP4 and audio, narration/caption timing, shot order, movement, framing and
   storyboard contact sheet; review pronunciation and artifacts by listening when possible.
   Correct issues and render again. Provide the video, a shot list reflecting the **final**
   timed edit, and contact sheet; disclose any review or renderer limitations.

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
word timestamp. Omit both `pacing` and `visualEvents` to retain the authored shot list and relative durations.

Alternatively, omit `pacing` and set `narration.visualEvents` to an ordered array such as
`[{"shotId":"village","start":0},{"shotId":"forest","start":2.5}]`.
Each event selects an existing shot ID at an absolute audio time and lasts until the
next event or audio end. Shot IDs may be used only once; the first start must be 0 and
intervals must be at least 0.2 seconds.
The visual edit is independent of narration segments; update its times when the audio changes.
The renderer does not automatically infer events or preserve movement across separate shots.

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
