# Narration System Technical Audit

## Status and scope

This is the Phase 1 audit of the current `jerviedavid/roblox-style-video` worktree. It is an inspection report only: no production source, template, test, or configuration files were changed for this audit. The pasted request ends during its acceptance criteria, so this audit treats the explicit Phase 1 requirements as complete and does not infer the missing criteria.

The project already contains uncommitted changes from the preceding 4K/60-fps task. Those changes were left untouched. Observations below describe the current worktree, not a clean upstream checkout.

## Executive summary

The repository is a dependency-free Node.js ES-module video-generation toolkit, not a blank video application. It already has a deterministic story-to-shot director, a CPU SDF renderer, character acting and facial animation, reusable camera grammar, free-form scenes and props, ASS captions, procedural music and sound effects, a soundtrack mixer, FFmpeg video assembly, and delivery checks. Those components are strong foundations for the requested narration workflow.

There is **no narration-first pipeline** today. Screenplay `line` beats are character dialogue. Their duration and caption timing are derived from text-reading estimates or per-line manual offsets, and those same dialogue events drive character lip-flap and acting. A recorded audio file can be attached to a dialogue line, but there is no distinct external narrator track, no TTS generator/provider adapter, no audio-to-word or audio-to-sentence alignment, and no narration timeline schema. Existing captions are useful ASS overlays, but their optional word/chunk reveal allocates a line's duration by text weights; it is not measured synchronization to recorded speech.

The least disruptive approach is to keep `dialogue[]` as character speech and add a separate narration event/timeline path. It should use the existing episode timeline, renderer, camera, scene builder, soundtrack mixer, ASS generation, and publish checks rather than creating a parallel renderer. Until a TTS provider is chosen and verified, importing a supplied narration file should be the complete offline path.

## Current system and reusable functionality

| Area | Verified current capability | Reuse for narration |
| --- | --- | --- |
| Runtime and CLI | Node.js ES modules, no `dependencies` or `devDependencies` in `package.json`; scripts include `direct`, `render`, `assemble`, `publish-kit`, `validate`, `sync:skill`, and tests. The renderer documentation states Node.js 18+ and FFmpeg for MP4/GIF packaging. | Keep the core path dependency-free; place optional provider integrations behind explicit adapters and configuration. See [`package.json`](../package.json) and [README quick start](../README.md#under-the-hood). |
| Story input | `director.mjs` parses bilingual screenplay text into `story.cast[]` and `story.scenes[].beats[]`. It recognizes scene headings, dialogue lines, actions, reactions, gags, transitions, music, props, sets, and publishing metadata. `directStory()` converts beats into a shot-based episode spec. | Reuse its cast, set, blocking, action, beat, and shot-generation logic. Do not feed external narration through the `line` beat path: that path assigns a speaker and is designed to animate a character speaking. See [`parseScreenplay`](../scripts/director.mjs#L280) and [`directStory`](../scripts/director.mjs#L547). |
| Episode timing | `planShotDurations()` honors per-shot `durationSec`, `clipSecPerShot`, and optional whole-episode `durationSeconds`. `buildEditTimeline()` derives shot windows, transition overlaps, and frame/plate times from that shot list. Both render and clip assembly use these helpers. | Make narration audio duration the timing authority only for narration-enabled episodes; preserve the current shot-duration behavior for legacy specs. See [`edit_pipeline.mjs`](../scripts/edit_pipeline.mjs#L99). |
| Character acting | `acting.mjs` provides deterministic gesture poses and speaking/listening/reaction behavior. `speakingWindows()` uses dialogue start/duration or estimated reading time; `perform()` lip-flaps the matching speaker and animates gestures. | Reuse gestures and reactions for visual beats. Narration events must not be added as actor dialogue or they will trigger lip-sync and speaker behavior. See [`acting.mjs`](../scripts/acting.mjs#L86) and [`perform`](../scripts/acting.mjs#L669). |
| Character and face libraries | `cast_library.mjs` exposes themed blocky cast palettes, outfits, accessories, and default face metadata. `face_library.mjs` supplies flat decal metadata, emotion mappings, and face painting support used by the renderer and director. | Reuse existing character IDs, faces, emotions, and prompts when generating scene actions. See [`cast_library.mjs`](../scripts/cast_library.mjs#L1) and [`face_library.mjs`](../scripts/face_library.mjs#L31). |
| Scenes and props | `scene_kit.mjs` accepts primitive-part props, sets, materials, colours, placements, attachments, and animation-like placement fields. The director resolves scene props/sets, blocking marks, and custom world landmarks. | Use the current JSON spec and scene builder for narration-driven visual actions rather than adding a second scene format. See [`scene_kit.mjs`](../scripts/scene_kit.mjs#L1). |
| Camera and transitions | `cinema_rig.mjs` defines shot sizes, angles, camera moves, transitions, and a cinematic camera solver. `edit_pipeline.mjs` implements overlapping transitions; the clip assembler maps supported transitions to FFmpeg filters. | Map narration events to existing camera vocabulary and shot fields. Avoid duplicating camera or transition implementations. See [`cinema_rig.mjs`](../scripts/cinema_rig.mjs#L47) and [`solveCinematicCamera`](../scripts/cinema_rig.mjs#L204). |
| Caption/subtitle generation | `buildAssSubtitles()` creates ASS captions, chat bubbles, title cards, stickers, and a progress bar. It supports Chinese/English modes, `*emphasis*` colouring, safe-zone/platform margins, wrapping, and `pop`, `classic`, or `words`/chunk styles. The `words` style splits text with `Intl.Segmenter` and assigns chunks proportional to estimated text reading weights. | Extend this ASS path to consume timestamped narration segments and emphasis metadata. Do not create a second subtitle renderer. Keep character dialogue caption behavior intact. See [`captionChunks`](../scripts/edit_pipeline.mjs#L882), [`captionLayout`](../scripts/edit_pipeline.mjs#L985), and [`buildAssSubtitles`](../scripts/edit_pipeline.mjs#L1040). |
| Narration/TTS/audio input | No TTS SDK or provider configuration is installed. `buildSoundtrack()` can decode a recorded audio file referenced by `dialogue[].audio`, position it at that dialogue event's start, normalize recorded lines, and combine it with the score, SFX, and optional music file. This is per-dialogue audio, not an independent narration channel. Decode failures warn and fall back to generated character blips unless blips are disabled. | Add a separate narration input and fail preflight clearly when a configured narration asset is missing or undecodable. Do not claim a TTS provider works until its adapter is implemented and tested. See [`buildSoundtrack`](../scripts/edit_pipeline.mjs#L1493) and its recorded-line path around [`edit_pipeline.mjs`](../scripts/edit_pipeline.mjs#L1687). |
| Audio timing and synchronization | The soundtrack uses episode/shot duration and dialogue start/end windows. Music is ducked around dialogue windows; score mood and SFX cues are attached to shots and transitions. Rendered audio is mastered and muxed with video. No function computes speech onset, forced alignment, sentence boundaries, or word timestamps from a narration recording. | Introduce one narration timeline used by visuals, captions, narration mixing, and validation. Keep inferred timing quality/confidence explicit; never label proportional text timing as audio-accurate. See [`buildSoundtrack`](../scripts/edit_pipeline.mjs#L1493) and [`encodeEpisode`](../scripts/edit_pipeline.mjs#L2054). |
| Audio analysis and QC | `publish_kit.mjs` probes video/audio metadata and uses FFmpeg `silencedetect`/`ebur128` for silence, loudness, and true peak; it also checks image quality and delivery metadata. This is delivery QC, not speech recognition or alignment. | Reuse FFmpeg metadata and loudness checks; add narration-specific duration, missing-track, clipping, and timeline-boundary checks. See [`probeVideo`](../scripts/publish_kit.mjs#L294), [`measureAudio`](../scripts/publish_kit.mjs#L358), and [`inspectDelivery`](../scripts/publish_kit.mjs#L467). |
| Render/edit pipeline | `render_preview.mjs` builds or reads the shot spec, renders resumable per-shot plates, creates ASS and a WAV soundtrack, then streams composited frames to FFmpeg. `assemble_clips.mjs` conforms video/stills, creates transitions, subtitles, a generated soundtrack, optional clip-audio mix, and a final encode. | Add narration at the shared timeline/audio-mix boundary; do not replace the renderer or fork clip assembly. See [`render_preview.mjs`](../scripts/render_preview.mjs#L5594), [`encodeEpisode`](../scripts/edit_pipeline.mjs#L2054), and [`assemble_clips.mjs`](../scripts/assemble_clips.mjs#L151). |
| Tests | Existing tests cover director parsing, camera, acting, caption formatting, sound mix, clip assembly, rendering, publishing, and validation. The seven files invoked by `npm test` include `run_tests.mjs`, `finish_publish_tests.mjs`, `story_arc_tests.mjs`, `motion_tests.mjs`, `look_tests.mjs`, `library_tests.mjs`, and `sound_tests.mjs`. There is no narration-specific test module. | Add deterministic narration, timeline, caption, mixer, sync, validation, and legacy-compatibility tests. Keep live TTS out of the automated suite. See [`package.json`](../package.json#L42) and [`tests/`](../tests). |
| Installable skill bundle | `sync_skill_bundle.mjs` copies a fixed list of root scripts plus walked references/templates/assets; it deliberately takes `SKILL.md` from the bundle itself. `npm run sync:skill` and `npm run validate` are the established maintenance commands. | Add new scripts to the explicit bundle list, update the canonical skill instructions, then sync and validate. Do not manually copy duplicate script files. See [`sync_skill_bundle.mjs`](../scripts/sync_skill_bundle.mjs#L29). |

## Existing captions, narration, and audio behavior

### Captions

- Dialogue events are collected from `shot.dialogue[]`; `start` and `dur` are offsets within a shot, defaulting to a cursor and `readingSeconds(text)`. The helper converts them to absolute timestamps using the shot timeline. See [`collectDialogue`](../scripts/edit_pipeline.mjs#L712).
- `readingSeconds()` is a text heuristic. In word/chunk mode, `captionChunks()` groups text by punctuation and size, then `buildAssSubtitles()` divides the dialogue's allotted interval by those chunks' text weights. This gives animated progressive captions, but it does not inspect the audio waveform or align words to speech.
- Emphasis marks are textual (`*word*`); the ASS renderer colours marked runs with the configured accent. Existing themes are not the six independently configurable theme/animation systems proposed in the request.
- Captions, dialogue bubbles, title cards, and stickers are written to ASS and rendered into the output through the FFmpeg finish graph. No SRT or separate caption-timeline JSON writer was found.

### Recorded audio and mixing

- `dialogue[].audio` is the available recorded voice input. The director preserves `beat.audio` on generated dialogue lines. Audio is decoded by FFmpeg to mono float samples, placed at the dialogue event start, and measured/levelled with other recorded lines.
- The soundtrack synthesizes procedural music and SFX, supports an optional user-supplied music file, and mixes audio with voice-first gain, ducking, reverb, and loudness limiting. Ducking is driven by dialogue event windows rather than a standalone narrator track.
- Character acting and captions both consume the same dialogue events. Therefore repurposing this field for narration would conflate narration with in-scene speech, produce actor mouth movement, and make speaker labels/bubbles misleading.
- Audio file reuse/caching, a provider-neutral TTS adapter interface, retries, provider metadata, and a narration audio cache do not currently exist.

## Data contracts and CLI

- No standalone JSON Schema files were found. Runtime inputs are plain JSON objects; `readSpecFile()` parses specs, and validation is distributed across existing scripts rather than enforced by a schema package.
- The primary visual episode spec is shot-based (`cast[]`, `shots[]`, `durationSeconds`, `audio`, `captions`, optional `look`, `publish`, platform/safe-zone fields). See [`custom_story_spec.json`](../templates/custom_story_spec.json).
- The screenplay template is a line-oriented bilingual text format with `TITLE`, `TONE`, `TARGET`, `HOOKTEXT`, `MUSIC`, `STYLE`, `PLATFORM`, `CAST`, `## SCENE`, and beat/dialogue lines. See [`screenplay_template.txt`](../templates/screenplay_template.txt).
- The higher-level story template is scene/beat-oriented JSON with `cast`, `scenes`, `beats`, `tone`, `pacing`, and publishing details. See [`story_template.json`](../templates/story_template.json).
- Existing npm entry points: `avatar`, `compile`, `check`, `render`, `render:blender`, `export:studio`, `direct`, `arc`, `assemble`, `publish-kit`, `sync:skill`, `test:discovery`, `test:discovery:remote`, `validate`, and `test`. The corresponding direct `node scripts/*.mjs` commands are also documented in the README and each CLI help.
- A narration project should be additive and versioned, and should reference the existing shot-spec format instead of changing the meaning of legacy `dialogue[]`, `audio`, or `durationSeconds` fields.

## Gaps, risks, and performance considerations

1. **No audio-authoritative timeline.** Render/assembly timing is derived from shot durations. Narration may be longer, shorter, or contain pauses that the current pipeline cannot use to place visual events or captions.
2. **No speech alignment.** `readingSeconds()` and chunk weights are useful fallbacks for typed dialogue, not accurate timing for recorded narration. Sentence/phrase captions should remain the fallback unless a real timestamp source is provided.
3. **Narration/dialogue coupling.** Dialogue events drive captions, character voice, lip-flap, acting, and music ducking together. A distinct narration track and event type are needed to prevent unwanted character lip-sync while preserving optional character dialogue.
4. **Audio end/offset validation.** Current recorded line placement uses the event start and copies decoded samples into the episode mix; there is no narration-specific duration/offset contract or preflight ensuring the audio ends inside its intended segment. The new path must handle explicit offsets and intentional silence and report overrun/missing audio.
5. **Current audio error handling is not suitable for required narration.** A failed line decode warns and can become synthetic blips; the music-file decode path also warns. For a required narration file, this would be a success-shaped render without narration. Narration preflight should stop with an actionable error.
6. **Fast pacing must be narration-aware.** Existing director coverage uses beat kind, emotion, and reading-time heuristics and produces variable shots; `story_arc.mjs` is advisory analysis of the resulting shot list. It does not derive scene boundaries from narrator audio. A new director should map narration events to existing shot/camera/actor fields and respect segment boundaries without mechanically cutting every N seconds.
7. **CPU and memory cost.** The SDF renderer is CPU-bound and renders plates for each required time sample. At higher output frame rates and quality, plate counts grow with duration and frame rate. `buildSoundtrack()` allocates multiple episode-length 44.1-kHz float buffers; memory therefore grows linearly with duration. Reuse plates, audio caches, and one streaming encode path; keep test audio short and deterministic.
8. **FFmpeg boundary and portability.** Rendering and audio decoding require external FFmpeg executables; the current package does not install them. Narration support should preserve that explicit prerequisite and avoid depending on a host-specific TTS installation for the import-audio workflow.
9. **Provider selection and credentials.** No provider is configured or verified in this repository. Choosing a commercial TTS provider, API endpoint, voice catalog, retry policy, or environment-variable name without user selection and official verification would be speculative. The import-audio workflow can proceed independently.
10. **Bundle drift.** The skill bundle has an explicit script list, so adding a narration script without updating `sync_skill_bundle.mjs` would leave the installable skill incomplete. Validation should be part of each implementation stage.

## Recommended implementation touchpoints

### Existing files to extend

- [`scripts/edit_pipeline.mjs`](../scripts/edit_pipeline.mjs): shared narration segment/timeline consumption, ASS event generation, audio mixing/ducking, duration checks, and encode input wiring. Keep existing dialogue behavior unchanged when narration is absent.
- [`scripts/render_preview.mjs`](../scripts/render_preview.mjs): load and validate optional narration configuration, connect the shared timeline to plate planning/rendering, make narrator audio available to the mixer, and continue using the existing SDF renderer and FFmpeg encoder.
- [`scripts/director.mjs`](../scripts/director.mjs): reuse screenplay parsing and existing scene/shot vocabulary; connect narration segments to visual direction without turning the narrator into a character speaker.
- [`scripts/assemble_clips.mjs`](../scripts/assemble_clips.mjs): support the same narration timeline/mix path when assembling externally generated clips.
- [`scripts/publish_kit.mjs`](../scripts/publish_kit.mjs) and [`scripts/drift_check.mjs`](../scripts/drift_check.mjs): add narration-specific duration, required-audio, timestamp, reading-speed, sync, and output checks while keeping existing advisory checks.
- [`scripts/sync_skill_bundle.mjs`](../scripts/sync_skill_bundle.mjs), [`skills/roblox-style-video/SKILL.md`](../skills/roblox-style-video/SKILL.md), [`package.json`](../package.json), and README/docs: package, document, and expose the workflow after implementation.

### New modules recommended

- `scripts/narration/narration_config.mjs`: normalize narration options, paths, voice/provider settings, and legacy defaults.
- `scripts/narration/narration_timeline.mjs`: validate/load the unified audio-referenced segment timeline; distinguish provider/manual/estimated timing and confidence.
- `scripts/narration/narration_analyzer.mjs`: FFmpeg-based duration/silence/metadata checks initially; reserve alignment-provider integrations for verified implementations.
- `scripts/narration/narration_validator.mjs`: preflight audio paths, timestamp monotonicity/bounds, segment coverage, audio duration, and sync constraints.
- `scripts/narration/narration_script.mjs`: convert user-supplied story/beat data into an editable narration script; remain deterministic and do not imply an LLM is bundled.
- `scripts/narration/visual_story_director.mjs`: map narration segments/events to existing scene, action, shot, and camera structures.
- `scripts/narration/narration_tts.mjs`: define the provider-independent adapter contract and cache/retry boundary. Do not implement a provider until it is selected and its official interface is verified; supplied audio remains a fully supported no-provider route.
- Extend the existing ASS generator rather than create a separate subtitle renderer. A separate `caption_animator.mjs` is only justified if it owns narration-event-to-ASS conversion without duplicating style, layout, and safe-zone logic.

## Test areas required before implementation is considered complete

- Legacy specs without narration keep current timing, captions, dialogue lip-sync, score, render, and publish behavior.
- Narration audio import with WAV and supported compressed audio, audio offsets, missing/unreadable file errors, duration mismatch, and intentional silence.
- Timeline validation: monotonic and bounded timestamps, overlapping segments policy, duration/offset handling, inferred timing confidence, and audio-authoritative total duration.
- Word timestamps from an explicit source versus phrase/sentence fallback; no false claim of exact word synchronization from estimated timing.
- Caption themes/animation and safe zones at portrait and horizontal sizes; readability floor/ceiling; ASS and SRT/JSON output where implemented.
- Narration does not trigger character lip-flap; optional dialogue still does.
- Narration/music/SFX gains, ducking attack/release, audio ending, no unintended gaps/clipping, and output duration alignment.
- Visual director event mapping, supported poses, camera/transition selection, pacing profiles, scene continuity, and no cut-per-word behavior.
- Narration disabled/enabled renders and assembled-clip outputs, including sample project smoke coverage.
- Skill bundle synchronization/validation and deterministic tests with generated short audio; no live TTS network calls.

## Audit conclusion

The repository has most of the required visual production and delivery infrastructure. The core missing architectural boundary is a **separate narration timeline and audio track** that can drive visual segments and captions without being mistaken for character dialogue. The safest implementation path is additive: accept an existing narration audio file first, add honest manual/sentence/phrase timing with confidence, route that same timeline through visuals, captions, mixing, and validation, and only then add verified optional speech alignment or TTS adapters.
