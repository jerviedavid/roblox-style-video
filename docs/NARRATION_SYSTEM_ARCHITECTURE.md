# Narration System Architecture

## Goals

Add a narration-led workflow to the existing renderer without replacing its SDF renderer, screenplay director, camera system, actor animation, sound kit, ASS subtitle path, FFmpeg encoder, or installable skill.

The central invariant is:

> For narration-enabled projects, the narration audio duration is the master clock. Narration segments, captions, visual shots, sound events, and final video all use absolute timestamps from the same timeline.

Existing projects remain on the existing shot-duration/dialogue timeline when `narration` is absent or disabled. Character `dialogue[]` keeps its current meaning and must not be used as a proxy for external narration.

## Pipeline

```text
Story / beat input
        |
        v
Narration script (editable text and segment IDs)
        |
        +----------------------------+
        |                            |
        v                            v
TTS adapter (optional)          User-supplied audio
        |                            |
        +-------------+--------------+
                      v
          Audio metadata + timeline
      provider/manual/alignment/ASR timing
                      |
          +-----------+-----------+
          |                       |
          v                       v
 Narration captions       Visual story director
 (ASS from timestamps)    scenes, shots, actions, cameras
          |                       |
          +-----------+-----------+
                      v
               Shared edit timeline
                      |
        +-------------+--------------+
        |             |              |
        v             v              v
     Renderer      Audio mix     SFX / score
        |             |              |
        +-------------+--------------+
                      v
          FFmpeg encode + delivery QC
```

The current renderer already composites frames and burns ASS at delivery size. The narration implementation should feed that path rather than add another video or subtitle engine.

## Module responsibilities

### Narration project configuration

Add an optional top-level `narration` block to the existing episode spec. A project with no block follows the current behavior unchanged.

```json
{
  "narration": {
    "enabled": true,
    "audio": "audio/narration.wav",
    "timeline": "narration.timeline.json",
    "trimToTimeline": false,
    "language": "en",
    "voice": "narrator_01",
    "speed": 1.0
  }
}
```

`audio` is a supplied recording or the output of a configured TTS adapter. It is not `audio.music`, and narration is not stored in `dialogue[].audio`. The timeline path is resolved relative to the project/spec file, like existing music and dialogue asset paths.

`trimToTimeline: true` explicitly uses the first `timeline.duration` seconds of a longer source audio file without changing that file. It is false by default; otherwise the media duration and timeline duration must agree within tolerance.

### Unified narration timeline

Use an explicit JSON timeline file rather than overloading `shot.dialogue[]`. Its timestamps are absolute seconds from the start of the narration audio. Keep timing provenance and confidence in the data so estimates cannot be mistaken for accurate alignment.

```json
{
  "version": "1.0",
  "duration": 45.2,
  "audio": {
    "path": "audio/narration.wav",
    "provider": "file",
    "voice": "narrator_01",
    "language": "en"
  },
  "timingSource": "manual",
  "segments": [
    {
      "id": "narration_001",
      "type": "narration",
      "start": 0.0,
      "end": 3.25,
      "text": "Nobody believed this poor boy would become rich.",
      "emphasis": ["poor boy", "rich"],
      "sceneId": "scene_001",
      "confidence": 1.0,
      "words": []
    }
  ]
}
```

Contract and validation:

- `duration` must agree with the probed narration audio within a documented tolerance. The probed audio duration determines the final timeline length; explicit intentional offsets and silence remain representable.
- Segment `start`/`end` values are finite, ordered, non-negative, and bounded by audio duration. Any supported overlaps must be explicit; otherwise overlapping narration segments are rejected.
- `timingSource` identifies `provider`, `forced-alignment`, `asr`, `sentence-segmentation`, or `manual` timing. Per-segment confidence is optional only for authoritative provider/manual data and required for inferred estimates.
- Word timestamps are optional. If no trustworthy word timestamps exist, present phrase or sentence captions and do not simulate precise karaoke timing.
- `emphasis` is independent of timing and may contain marked phrase text or validated word ranges.
- `sceneId` connects a narration segment to visual direction. A segment may map to multiple shots; a shot may reference one or more narration segments.

Timing-source priority follows the request: provider word timestamps, verified forced alignment, speech-recognition timestamps, sentence-level segmentation, then explicit manual timing when no better source is provided. User corrections should be retained as overrides with provenance, not silently discarded.

### TTS adapter boundary

Keep TTS provider-specific code outside the timeline, director, renderer, and mixer. The adapter contract is:

```js
generateSpeech({
  text,
  voice,
  language,
  speed,
  outputPath,
  providerOptions
});
```

An adapter returns the generated audio path, probed duration/format metadata, provider and voice identifiers, and any timing metadata the provider actually returns. It must surface provider errors, support deterministic cache keys, and read credentials only from documented environment/configuration sources. No provider is selected in this architecture because the repository currently has no TTS SDK or verified provider integration. Until the user selects one and its official interface is verified, file import is the supported narration source and no live TTS integration should be claimed.

### Visual story director

Add a narration-specific director that consumes story beats and timeline segments and emits the existing `cast[]`, `shots[]`, scene, action, camera, prop, and sound-cue vocabulary. It can reuse `directStory()` patterns and `cinema_rig.mjs` but must not route narration text through screenplay `line` beats.

Each generated shot references one or more narration segment IDs and receives an absolute window from the shared timeline. Shot changes may occur within a narration segment when story events require it; one sentence need not equal one shot. Pacing profiles (`fast`, `balanced`, `cinematic`) provide target durations and cut opportunities, but event boundaries, continuity, action duration, and readability take precedence over rigid periodic cuts.

The director should use only poses/actions currently supported by `acting.mjs` and the renderer. Unsupported requested actions should be validated and reported, not silently mapped to a similar action.

### Caption generation and animation

Extend `buildAssSubtitles()` to consume narration timeline segments as a separate layer. Keep existing dialogue captions, bubbles, title cards, stickers, safe zones, and emphasis marks backward-compatible.

The first implementation should reuse ASS styles/events and add the requested themes, entrance/exit animations, phrase timing, and optional active-word styling where timestamp accuracy permits. `word-by-word` mode is allowed only with trustworthy word timestamps; sentence/phrase timing uses phrase or sentence display. Every caption event uses narration timeline timestamps directly—never a second text-duration estimate.

Where required, generate companion SRT and JSON from the same normalized caption events. ASS remains the animated/burned-in output; SRT/JSON must be derived representations of the same event list.

### Audio mix and synchronization

Extend the existing soundtrack builder with a distinct narration bus:

- Narration audio is mixed as a separate source, gains/normalization are configurable, and it remains the most prominent voice.
- Music ducking is driven from the same narration event or speech windows used by the captions. SFX remain anchored to shot/event time; they duck under narration.
- Existing dialogue audio and lip-sync behavior remain separate and continue to work.
- Final audio is trimmed/padded only according to explicit timeline policy; mismatches are preflight errors or named warnings, not silent fallback.
- FFmpeg encoding, loudness measurement, BT.709 output, and publish checks remain the delivery path.

### Render and legacy compatibility

Narration-disabled specs continue through the existing `planShotDurations()` and `buildEditTimeline()` behavior. Narration-enabled specs derive timeline duration from the probed narration audio, associate shots with segment windows, and adapt those windows into the renderer's frame plan. The existing camera solution and SDF plate renderer remain unchanged as rendering engines.

Any new optional fields are additive. Existing `dialogue`, `audio.music`, `audio.sfx`, captions modes, platform safe zones, resolution, frame-rate, and publish metadata retain their current meanings.

## Error behavior and preflight

Before rendering, validate:

1. Narration audio exists, is readable by FFmpeg, has a supported stream, and has a positive duration.
2. The timeline parses and its duration agrees with the audio.
3. Segment/word timestamps are finite, ordered, and bounded.
4. Caption text and emphasis can be encoded in ASS; required output directories are writable.
5. Visual references resolve to existing cast members, scenes, props, and supported actions.
6. Audio, video, and expected output duration agree within configured tolerance.

When narration is enabled, missing or undecodable narration is a hard preflight failure. Do not silently substitute synthetic blips, silence, or a successful-looking output. Errors should identify the project file, asset path, or segment ID.

## Performance and operations

- Start with imported audio and manually supplied phrase/sentence timing; it requires no network calls or new runtime dependency.
- Cache TTS output by provider/model, voice, language, speed, normalized text, and relevant provider options. Never include credentials in a cache key or log.
- Cache audio analysis and generated timelines by audio content hash plus analyzer/version.
- Reuse existing plate manifests and resumable shards. Do not rerender unchanged visuals merely because caption styling changes.
- Keep audio processing streaming where practical. The existing soundtrack allocates duration-sized buffers, so cap/measure memory for long episodes and avoid duplicating full-resolution audio buses.
- Keep FFmpeg as the existing external requirement and expose clear preflight checks for it.
- Test TTS adapters with mocks or fixtures; automated tests must not make live provider calls.

## Open provider decision

The codebase does not establish a preferred TTS provider. Implementation can complete the audio-import, timeline, captions, visual direction, mix, validation, and sample workflow without one. A provider adapter should be added only after the user selects a provider or explicitly requests a no-provider/manual-audio-only first release.
