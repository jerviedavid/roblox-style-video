# Isolated blocky 3D story pipeline

This pipeline uses the bundled `skills/dskills/dskills2/Roblox Animation/blocky-3d-story-video/blocky-3d-story-video.skill`.
It extracts the studio into `pipelines/blocky/workspace/studio`, installs its own
Node and Python dependencies, and copies the bundled extra sound effects there.
The workspace is ignored by Git and does not change the root Roblox renderer
or the 2D Vintage pipeline.

On Windows, from the repository root:

```powershell
python pipelines\blocky\pipeline.py sample
```

The sample generates a **robotic test voice** from the bundled example story,
aligns it, builds the project and mixes audio, then renders a two-second
720x960, 30 fps preview at `pipelines/blocky/workspace/studio/out/example_preview.mp4`.
The first run installs dependencies, downloads a speech model and downloads
Remotion's browser if needed; allow time and disk space. On Windows, the runner
reuses an installed Playwright headless Chromium if available. To select a
specific browser, set `$env:BLOCKY_BROWSER = 'C:\path\to\chrome.exe'` before
running it; otherwise Remotion downloads its own browser. The test voice is not intended
for publishing. For a real story, use your own approved script and narration.

To make a new video, scaffold a project from the repository root:

```powershell
python pipelines\blocky\pipeline.py new <name>
```

Author its `script.txt`, `cast.json` and `story.json` following
`skills/dskills/dskills2/Roblox Animation/blocky-3d-story-video/README.txt`
and the extracted skill's `references/` documents. The `new` command sets the
story's `audio` field to `audio/<name>.wav`, but **replace its example script
and story** with your original, approved work before publishing. Record
narration as `projects/<name>/audio/narration.wav`, then run this **from the
studio folder**:

```powershell
.\.venv\Scripts\python scripts\align.py projects\<name>\audio\narration.wav projects\<name>\script.txt projects\<name>\words.json
```

From the repository root, build and review a storyboard before the full render:

```powershell
python pipelines\blocky\pipeline.py storyboard <name>
```

This creates `projects/<name>/final.json` and a storyboard sheet in `out/`.
After approving the storyboard, mix the audio from the studio folder:

```powershell
.\.venv\Scripts\python scripts\mix_audio.py projects\<name>\audio\narration.wav projects\<name>\words.json public\audio\<name>.wav --sounds projects\<name>\sounds.json --sfx-dir sfx
```

Render from the repository root, optionally limiting frames for a preview:

```powershell
python pipelines\blocky\pipeline.py render <name> --frames 60
python pipelines\blocky\pipeline.py render <name>
```

The finished MP4 is `workspace/studio/out/<name>.mp4`. Review the script,
voice, cast and storyboard before rendering a publication-quality video;
see the extracted `SKILL.md` for those approval gates and quality checks.
