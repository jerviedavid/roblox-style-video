# Isolated Vintage Dossier documentary pipeline

This Windows-friendly runner copies `skills/dskills/dskills1/Voxstyle documentary/VintageDossier-Pack`
into `pipelines/dossier/workspace/studio` and never edits the downloaded pack,
the Roblox renderer, or the other pipelines. The studio and outputs are gitignored.
Requires Python 3.10+, Node.js 18+, npm and ffmpeg/ffprobe. Setup installs
the studio's Remotion dependencies and an isolated Python environment.

From the repository root:

```powershell
python pipelines\dossier\pipeline.py sample
```

This generates procedural textures/SFX and renders a silent two-second
1920x1080 self-test video and a still in
`pipelines/dossier/workspace/studio/99-exports/`. Windows can reuse an existing
Playwright headless browser; alternatively set
`$env:DOSSIER_BROWSER = 'C:\path\to\chrome.exe'`. Otherwise Remotion downloads
its browser.

For your own documentary:

```powershell
python pipelines\dossier\pipeline.py new my-topic
```

This registers a new Remotion composition and writes starter files in
`workspace/studio/00-setup/engine/src/videos/my-topic/`. Edit `timeline.json`
(`duration` must equal the voice length plus one second) and `Video.tsx`;
the registered composition duration follows the timeline. Replace the starter text and
layout with researched, sourced, original work; optional card images go in
`engine/public/my-topic/` and are referenced by filename in `cards[].image`.
See the pack's `MASTER-PROMPT.md` and `.claude/skills/dossier-pipeline/SKILL.md`
for research, alignment, archival images, maps and approval gates. The included
WW2 example lacks its photographs and is reference code, not a renderable video.

After you have approved a script, narration, and imagery:

```powershell
python pipelines\dossier\pipeline.py mix my-topic C:\path\to\voice.wav
python pipelines\dossier\pipeline.py render my-topic --preview
python pipelines\dossier\pipeline.py render my-topic
```

`mix` checks the timeline's duration against the narration and synthesizes a
voice-forward soundtrack with procedural SFX. `render --preview` creates a
five-second half-size review clip; the full render creates resumable 60-second
silent chunks and muxes the soundtrack into `99-exports/my-topic.mp4`. For
revisions, delete only chunks affected by the changed frames before rerunning
the full render. Supply only images and narration you have rights to use.
