# Cartoon short pipeline (`skill2rick`)

This independent pipeline uses the primary `cartoon-audio-short` skill's `cartoon-short-kit` from `skills/dskills/skill2rick/drive-download-20261218T085207Z-1-001`. Its assets and each new project live under `pipelines/cartoon-short/workspace/`, not in the downloaded package or any other pipeline. Requires Python 3, Node.js 22.6+, npm, Git, ffmpeg/ffprobe, and Playwright's Chromium (the installed Playwright 1.56 browser revision 1194 is suitable). Setup installs the pinned Three.js/Playwright dependencies, fetches the MIT-licensed drawing library missing from the package, and builds the character module in your workspace. It does **not** run the package's Unix-only `setup.sh`, which writes to shared `/tmp` paths and assumes symlinks.

Run from the repository root in PowerShell:

```powershell
python pipelines\cartoon-short\pipeline.py setup
python pipelines\cartoon-short\pipeline.py new soldier-demo
python pipelines\cartoon-short\pipeline.py sample soldier-demo
python pipelines\cartoon-short\pipeline.py sheet soldier-demo
python pipelines\cartoon-short\pipeline.py render soldier-demo --frames 0-59
python pipelines\cartoon-short\pipeline.py timing soldier-demo C:\path\voice.wav C:\path\script.txt
python pipelines\cartoon-short\pipeline.py render soldier-demo --voice C:\path\voice.wav
```

`new` creates an editable copy of the bundled **worked example** at `workspace/projects/<name>/`; it is not an original story. Edit `web/story.js` (shot frames and `TOTAL`), `web/main.js` (world) and `web/roman.js` (cast). After editing the cast, run `python pipelines\cartoon-short\pipeline.py cast <name>` to rebuild `web/toon.js`. `sheet` renders each shot midpoint and writes `out/contact-sheet.jpg` for visual review (requires Pillow). Rendered frames and MP4s are under that project's `work/frames/` and `out/`. `sample` encodes 12 frames (0.4 seconds) without narration; `render` with no range encodes every story frame. Use `--voice` only after `timing` and setting `TOTAL` to `frames30`; the runner rejects audio whose duration differs by more than one frame. It never stretches or edits the narration content.

The supplied kit has **no `mix.py`** despite its skill instructions referencing one. This runner does not pretend to add a 50%-level music/SFX mix: it exports silent video, or video with the supplied voice only. The bundled `audio.py` is an example of old audio synthesis, not an approved mixer and is not run automatically. The separately bundled `2D-Animation/reachmora-2d-longform.zip` is a different skill and is not modified here. Do not publish the sample story as factual history without verifying the claims, replacing the narration, and making an original story.
