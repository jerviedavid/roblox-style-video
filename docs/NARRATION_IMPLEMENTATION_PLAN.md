# Narration System Implementation Plan

## Constraints

- Implement additively in the existing repository; do not replace the SDF renderer or duplicate its camera, ASS, audio, or assembly functionality.
- Preserve current behavior for projects without `narration.enabled`.
- Treat narration audio duration and its timeline as authoritative in narration mode.
- Keep narrator events distinct from actor dialogue, character lip-sync, and dialogue bubbles.
- Start with manually supplied audio and timestamped segments. Do not claim exact word alignment without a source that provides or verifies it.
- Do not choose or invent a TTS provider. The file-input workflow must work without a paid service.
- After source changes, use the repository bundle synchronizer and validator; do not manually copy scripts into the skill bundle.

## Progress

- **Complete:** Phase 1 audit and Phase 2 architecture/plan documents.
- **Implemented initial slice:** provider-free narration timeline loading/validation; FFprobe duration authority; separate ASS phrase captions; supplied-audio voice mix and narration-window music ducking; duration synchronization in local render and clip assembly; one sample spec and timing guide.
- **Still pending:** word-level synchronized caption themes/exports, visual story-director automation, CLI authoring/analysis commands, full sample render with an actual recording, and any TTS/alignment adapter.

## Proposed stages

### Stage 1 — Audit and architecture (complete)

- Deliver `docs/NARRATION_SYSTEM_AUDIT.md`.
- Deliver `docs/NARRATION_SYSTEM_ARCHITECTURE.md`.
- Deliver this implementation plan.
- No production-source modifications in this stage.

### Stage 2 — Timeline contract and validation (initial implementation complete)

- Add a versioned narration timeline example and normalize/validate helpers under `scripts/narration/`.
- Validate audio path/duration, timing provenance, segment bounds/order, optional word bounds, confidence, scene references, and intentional silence.
- Keep existing episode specs valid; add tests proving no-narration defaults remain unchanged.
- No TTS network calls or new package dependencies.

### Stage 3 — Audio import and narration mixing (initial implementation complete)

- Add an external narration audio bus to the current soundtrack/edit pipeline.
- Resolve input paths relative to the episode/spec and probe metadata with existing FFmpeg tooling.
- Mix narration above music/SFX, duck the music from narration activity, and preserve character dialogue/voice blips and their independent duck behavior.
- Make missing/invalid narration a clear preflight error; test multiple formats through FFmpeg fixtures where available and deterministic generated WAV test audio.

### Stage 4 — Unified timing through render and assembly (duration synchronization implemented)

- Add a narration-mode timeline adapter that maps absolute segment/shot intervals to render frames and output duration.
- Keep the legacy `buildEditTimeline()` path unchanged when narration is disabled.
- Wire both `render_preview.mjs` and `assemble_clips.mjs` to the same adapter and validation.
- Test 24/30/60-fps frame boundaries, offsets, intentional silence, end alignment, overlap policy, and transition constraints.

### Stage 5 — Narration captions (phrase-timing implementation complete)

- Extend `buildAssSubtitles()` to merge dialogue captions with distinct timestamped narration captions.
- Implement requested caption theme configuration, readable pop/bounce/fade options, emphasis styling, line wrapping, and mobile-safe placement using existing ASS and safe-zone helpers.
- Produce phrase/sentence captions whenever word timestamps are absent; add SRT and caption-JSON export only from the same normalized caption event data.
- Test timing, emphasis, readability/line length, multilingual segmentation, horizontal and vertical layouts, and no narrator bubbles/lip-sync.

### Stage 6 — Narration visual director and pacing

- Implement `scripts/narration/visual_story_director.mjs` mapping story events and narration segments to current scene/shot/action/camera fields.
- Add `fast`, `balanced`, and `cinematic` profiles as cut targets, never fixed-duration chopping.
- Reuse camera moves, transitions, acting gestures, cast/face libraries, and free-form scene/prop builders.
- Validate action names and references; unsupported actions should produce actionable errors or warnings.
- Add deterministic tests for introductions, discoveries, reactions, conflict, reveals, pacing, continuity, and no cut-per-word behavior.

### Stage 7 — Narration script/config CLI

- Add only the CLI commands needed for script validation, audio analysis/timeline validation, caption output, and narration rendering; follow existing standalone Node CLI conventions.
- Add npm aliases only after their direct commands work and document required input/output paths.
- Keep script generation editable and deterministic; do not imply a bundled language model or invent a provider.

### Stage 8 — Sample project and documentation

- Create `examples/narration/poor-boy-treasure/` with an original story, narration text, project spec, timeline, character/scene inputs, and instructions to supply a narration recording.
- Make the example runnable without paid APIs once an audio file is supplied. Include a short deterministic generated WAV fixture for automated tests, not as a substitute for realistic narration.
- Update README, relevant audio/cinematography references, and `skills/roblox-style-video/SKILL.md`.

### Stage 9 — Bundle, validation, and end-to-end verification

- Add every new runtime file to `scripts/sync_skill_bundle.mjs`'s explicit `BUNDLE_FILES` list.
- Run `npm run sync:skill`, `npm run validate`, `npm run test:discovery`, and `npm test`.
- Run a short sample render with supplied/test audio and inspect FFprobe metadata, duration, narration presence, caption timestamps, and publish report.
- Check the final diff and ensure generated media/temp files are under the sample's documented output directory or session storage.

### Stage 10 — Optional verified TTS/alignment adapters

- Only after provider selection, verify official provider docs and supported timing/metadata.
- Implement the adapter behind the provider-neutral interface with env-based credentials, cache keys, explicit errors, rate-limit/retry handling, and mocked deterministic tests.
- Add forced alignment or ASR only after selecting a maintained tool/provider and documenting its runtime/cost/accuracy tradeoffs.

## Test matrix

| Area | Focused test |
| --- | --- |
| Backward compatibility | Existing episode specs without narration still resolve the same timeline, sound, captions, and render defaults. |
| Audio import | Existing-file WAV/MP3 decode through FFmpeg; missing, corrupt, and unsupported audio fail narration preflight with the exact asset path. |
| Timeline | Audio duration, offsets, manual silence, segment order/bounds, word bounds, timing source/confidence, and final output duration. |
| Captions | Narration timestamps are used directly; phrase fallback is honest; word mode requires valid word timings; styles/emphasis/wrapping/safe zones remain readable. |
| Visual direction | Event-to-shot mapping, named references, supported acting poses, profile targets, continuity, and camera grammar. |
| Audio mix | Narration-first levels, music ducking, SFX ducking, simultaneous actor dialogue, fades, no truncation/clipping, and output duration. |
| Render/assembly | Narration enabled/disabled for local renderer and assembled clips; subtitle/audio timeline synchronization; short smoke render. |
| Bundle | New scripts present and identical after sync; `npm run validate` succeeds. |

## Decisions held pending user input

- **TTS provider:** none is selected in the repository or pasted request. The first implementation should accept user-supplied narration audio and avoid provider-specific API work. Before adding a live TTS adapter, ask which provider the user wants or confirm manual-audio-only scope.
- **Alignment source:** no speech alignment/ASR dependency is installed. Start with explicit timeline data and honest phrase/sentence fallback; choose an alignment tool only after its accuracy, license, platform support, and runtime are verified.

## Completion gates

Do not begin provider-specific work or claim end-to-end narration success until:

1. The audit and architecture are accepted or any requested changes are incorporated.
2. Narration audio is separate from dialogue and is the timing authority.
3. Legacy tests pass and new deterministic tests pass.
4. A sample with actual supplied narration audio renders with synchronized captions and no unintended actor lip-sync.
5. Package, skill bundle, docs, and output metadata are validated.
