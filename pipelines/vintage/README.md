# Isolated 2D Vintage video pipeline

This pipeline uses the bundled `skills/dskills/dskills1/2D-Vintage-Animation.plugin`
without installing it into the existing Roblox-style video pipeline. The plugin
is a Claude plugin, but its self-contained example can render locally with
Python 3.10+, Node.js 18+, npm, ffmpeg and Playwright Chromium.

From the repository root on Windows:

```powershell
python pipelines\vintage\pipeline.py sample
```

The first run extracts the plugin into `pipelines/vintage/workspace/plugin`,
scaffolds `pipelines/vintage/workspace/video`, and installs its own npm
dependencies and browser. It then renders the first 60 frames (2 seconds) of
the bundled example to `pipelines/vintage/workspace/video/out/vintage-sample.mp4`.
This sample has no voice or music because the plugin bundles only an example
animation and word timings, not the original voice recording.

To make a longer, authored video, edit the isolated project's `web/story.js`
and `web/main.js`, adjust its `N` frame count, and run:

```powershell
python pipelines\vintage\pipeline.py render --audio C:\path\to\your\mix.wav
```

Omit `--audio` for a silent render. The output is
`pipelines/vintage/workspace/video/out/vintage-video.mp4`. See the plugin's
`skills/2d-vintage-animation/SKILL.md` in the extracted plugin for the full
voice, captions, sound and story-authoring workflow. The command renders
frames 0 through `N - 1` at 30 fps; ensure the soundtrack matches that length.
The isolated workspace is gitignored. Neither this runner nor its npm install
changes the root `package.json`, scripts, or Roblox renderer.
