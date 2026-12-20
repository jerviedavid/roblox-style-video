# Claude.ai Vintage video handoff

This ZIP contains a complete copy of the Vintage **source kit**, its audio and caption tools, vendored Three.js, the pinned Playwright lockfile, and a portable runner. Enable **Create and edit files** in Claude.ai. Upload this ZIP plus your own script and/or audio. Ask Claude to extract the archive in its computing environment, then work in `vintage-claude/`.

If Claude.ai refuses ZIP attachments, do not rename the file to fake a supported format. Use a Claude Code cloud session with the repository instead; ZIP uploads are not listed among the [documented Claude.ai chat file types](https://support.claude.com/en/articles/8241126-upload-files-to-claude).

The project is initially the bundled **65.43-second example**, not your own story. Create and review an original episode specification before publishing. The supplied `work/PLAN.md` shows the bundled story structure. Read `tools/STANDARDS.md` for the supplied audio, caption, and production guidance. Do not represent the bundled example as a newly generated original film.

## Story intelligence

Optional AI provider variables:

```bash
export VINTAGE_AI_PROVIDER=openai-compatible
export VINTAGE_AI_API_KEY=your-key
export VINTAGE_AI_BASE_URL=https://api.openai.com/v1
export VINTAGE_AI_MODEL=gpt-4o-mini
```

Do not put credentials in the ZIP or committed files. Use `--provider none` for deterministic fallback. An AI call or preview render is not reported as successful unless the provider or renderer actually completes.

The ZIP also contains `story_intelligence/`, an asset-aware planning and
validation toolset. Before asking an external writing model for a script, run:

```bash
python3 runner.py story-intel discover
python3 runner.py story-intel hooks
python3 runner.py story-intel concepts --topic "a gentle mystery about a paper boat" --seconds 60
```

This creates five different concept engines and copy-ready prompts under
`workspace/planning/story-intelligence/packs/`. It compares concepts with
approved entries in `story_intelligence/episodes.json`; similarity is advisory,
not a copyright or monetization verdict. The model must return an episode JSON
object matching `story_intelligence/episode.schema.json`. Validate it before
storyboarding or adapter generation:

```bash
python3 runner.py story-intel validate /path/to/episode.json --audio /path/to/final-mix.wav
python3 runner.py story-intel review /path/to/episode.json
python3 runner.py story-intel storyboard /path/to/episode.json
python3 runner.py story-intel adapt /path/to/episode.json
```

Review the storyboard, generated adapter, audio, licensing, age suitability,
and originality findings yourself. The adapter is written to a new isolated
directory and does not change `web/story.js` or the bundled sample. The catalog
contains only capabilities verified from this renderer. Narration, dialogue,
music, and sound effects are external mix cues; the renderer does not play
them. To add an entry to approved history, complete human review first and run
`story-intel approve` with `--confirm`; only similarity warnings can be
explicitly accepted with `--accept-similarity`.

If you use the supplied Python audio/caption tools, install `tools/requirements.txt` in the sandbox if those packages are not already available. Supply a finished audio mix with `--audio`; the runner does not synthesize a voice or soundtrack by itself.

From `vintage-claude/` in a shell:

```bash
python3 runner.py doctor
python3 runner.py sample
python3 runner.py render --frames 60
python3 runner.py render --audio /path/to/finished-mix.wav
python3 runner.py story-intel concepts --seconds 60
```

By default the runner uses CPU SwiftShader for headless WebGL. It installs the pinned Playwright package and Chromium on first render; Node/npm, Python, ffmpeg/ffprobe, usable Chromium system libraries, and network access to package sources must be available. It cannot grant permissions or bypass network restrictions. If setup fails, report the exact error instead of claiming a video was produced. Video goes to `out/vintage-<start>-<end>.mp4`; a 12-frame sample is `out/vintage-0-11.mp4`. The runner prints the elapsed frame-rendering and encoding time and writes exact timing details beside the video as `out/vintage-<start>-<end>.render.json`; setup and dependency installation are excluded. For long animations or the 30 MB Claude.ai download limit, render consecutive parts with `--start 0 --frames 300`, then `--start 300 --frames 300`, and so on. With `--audio`, the input must match the whole story; each part receives the matching audio segment.

Claude.ai code execution has task-duration limits. A full 65-second WebGL animation may not complete in one session, even if a short sample works. Uploading the ZIP to an ordinary chat without code execution enabled cannot run the pipeline.
