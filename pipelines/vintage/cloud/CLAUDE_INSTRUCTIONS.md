# Claude.ai Vintage video handoff

This ZIP contains a complete copy of the Vintage **source kit**, its audio and caption tools, vendored Three.js, the pinned Playwright lockfile, and a portable runner. Enable **Create and edit files** in Claude.ai. Upload this ZIP plus your own script and/or audio. Ask Claude to extract the archive in its computing environment, then work in `vintage-claude/`.

If Claude.ai refuses ZIP attachments, do not rename the file to fake a supported format. Use a Claude Code cloud session with the repository instead; ZIP uploads are not listed among the [documented Claude.ai chat file types](https://support.claude.com/en/articles/8241126-upload-files-to-claude).

The project is initially the bundled **65-second example**, not your own story. Before publishing, author original animation by changing `web/story.js`, `web/main.js`, and `web/cast.js`; set `N` in `web/story.js` to the final narration duration times 30, rounded to the nearest frame. The supplied `work/PLAN.md` shows the story structure. Read `tools/STANDARDS.md` for the supplied audio, caption, and production guidance. Do not represent the bundled example as a newly generated original film.

If you use the supplied Python audio/caption tools, install `tools/requirements.txt` in the sandbox if those packages are not already available. Supply a finished audio mix with `--audio`; the runner does not synthesize a voice or soundtrack by itself.

From `vintage-claude/` in a shell:

```bash
python3 runner.py doctor
python3 runner.py sample
python3 runner.py render --frames 60
python3 runner.py render --audio /path/to/finished-mix.wav
```

By default the runner uses CPU SwiftShader for headless WebGL. It installs the pinned Playwright package and Chromium on first render; Node/npm, Python, ffmpeg/ffprobe, usable Chromium system libraries, and network access to package sources must be available. It cannot grant permissions or bypass network restrictions. If setup fails, report the exact error instead of claiming a video was produced. Video goes to `out/vintage-<start>-<end>.mp4`; a 12-frame sample is `out/vintage-0-11.mp4`. For long animations or the 30 MB Claude.ai download limit, render consecutive parts with `--start 0 --frames 300`, then `--start 300 --frames 300`, and so on. With `--audio`, the input must match the whole story; each part receives the matching audio segment.

Claude.ai code execution has task-duration limits. A full 65-second WebGL animation may not complete in one session, even if a short sample works. Uploading the ZIP to an ordinary chat without code execution enabled cannot run the pipeline.
