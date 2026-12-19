# Isolated 2D Vintage video pipeline

This pipeline uses the bundled `skills/dskills/dskills1/2D-Vintage-Animation.plugin`
without installing it into the existing Roblox-style video pipeline. The
Vintage plugin and authored video project are included under `workspace/`.
The plugin is a Claude plugin, but its self-contained example can render
locally with Python 3.10+, Node.js 18+, npm, ffmpeg and Playwright Chromium.

The included project is **The Moon That Followed Us**. Its finished vertical
video is `workspace/video/out/the_moon_that_followed_us.mp4`. The checked-in
workspace contains source files and this final video; local Python/Node
environments, generated audio stems, voice references, frame sequences, and
other render intermediates are excluded. In particular, `zd3.wav` is not
distributed. Supply a voice reference you have permission to use if generating
a new cloned narration.

From the repository root on Windows:

```powershell
python pipelines\vintage\pipeline.py sample
```

If the included plugin or project is absent, setup extracts the plugin into
`pipelines/vintage/workspace/plugin` and scaffolds
`pipelines/vintage/workspace/video`. Setup installs the project's npm
dependencies and browser as needed. It then renders the first 60 frames (2
seconds) of the bundled example to
`pipelines/vintage/workspace/video/out/vintage-sample.mp4`.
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
the workspace's local environments and generated render intermediates are
gitignored. Neither this runner nor its npm install changes the root
`package.json`, scripts, or Roblox renderer.

## Portable Claude.ai chat upload

To create a compact, standalone upload (the original plugin, bundled renderer,
tools and pinned dependencies, without generated frames or installed packages):

```powershell
python pipelines\vintage\cloud\build_bundle.py
```

Upload `pipelines/vintage/vintage-claude-upload.zip` to Claude.ai with **Create
and edit files** enabled and ask it to follow the included
`CLAUDE_INSTRUCTIONS.md`. The ZIP can be extracted without the repository.
Claude's code-execution environment still needs Node/npm, ffmpeg, browser
system libraries, and permission to install Playwright Chromium; a chat upload
alone does not guarantee a render. Try the 12-frame sample first and use
short segments for longer videos. Claude's [documented chat upload
formats](https://support.claude.com/en/articles/8241126-upload-files-to-claude)
do not explicitly include ZIP: if the attachment is rejected, use Claude Code
cloud with the repository instead. The archive is committed alongside the
builder so it can also be downloaded directly. Rebuild and commit the archive
after changing the portable runner or instructions. For other pipelines, follow the
[portable packaging skill](../../skills/portable-pipeline-zip/SKILL.md);
they are not automatically portable.
