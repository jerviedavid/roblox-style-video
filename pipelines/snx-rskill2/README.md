# Snx Blender pipeline for the rskill2 downloads

This isolated pipeline runs the locally downloaded `snx-style` skill and its
camera and 3D-check sister skills. It discovers the HDRIs and ambientCG
textures under `skills/dskills/rskill2` and keeps all scene builds, frame
renders, reviews, and finished videos under its own ignored `workspace`
directory. It does not modify the main Roblox renderer or the extracted skill.

## Requirements

- Blender 4.2 or newer
- FFmpeg
- Python 3 with Pillow and NumPy
- The Roblox Starter Rig and HD Faces required by the Snx skill
- A recorded narration file and its word timings JSON

Downloaded assets are detected automatically by file name. Each new model
must use a documented prop slot or an explicit scene-script import; the
pipeline intentionally does not guess placements or timing. VDB volumes are
not currently consumed by the Snx scripts and must be treated as unsupported
until dedicated Blender wiring is added. The skill's setup check reports
required assets that still need to be supplied. The rig download is not
included in this repository; do not redistribute its files.

Run `audit-assets` before rendering or publishing. It produces a deterministic
machine-readable catalog with file hashes, format signatures, pipeline
consumers, license provenance status, and large-file warnings:

```powershell
python pipelines\snx-rskill2\pipeline.py audit-assets
python pipelines\snx-rskill2\pipeline.py audit-assets --strict
```

The asset formats, prop slots, and GitHub policy are documented in the
[rskill2 asset library guide](../../skills/dskills/rskill2/README.md).
Different original scene scripts can reuse the same library while producing
varied story settings, camera plans, character actions, and narration.

## Set up

From the repository root in PowerShell:

```powershell
python pipelines\snx-rskill2\pipeline.py init
python pipelines\snx-rskill2\pipeline.py prepare-assets
python pipelines\snx-rskill2\pipeline.py setup
python pipelines\snx-rskill2\pipeline.py check
```

`init` writes `pipelines\snx-rskill2\workspace\snx_config.json`. It points
`assets_dir` at the local rskill2 download folder and stores project output in
`pipelines\snx-rskill2\workspace\project`. If Blender is not on `PATH`, edit
the `blender` value in the config to its full executable path. If your assets
are elsewhere, pass `--assets-dir` to `init` or edit `assets_dir`.
`prepare-assets` expands the nested Quaternius and KayKit animation packs into
short-path folders under `skills\dskills\rskill2\_snx_extracted` so the skill's
automatic asset search can find them on Windows. It does not modify or delete
the original archives. This generated directory is ignored by Git.

The default config and output folders are ignored by Git. To use a different
config, pass `--config <path>` to each command. A different skill checkout can
be selected with `--skill-root <snx-style-skills-main-folder>`.
`setup` installs Pillow and NumPy into an isolated `.venv` under the project
folder and runs the skill's setup check. Blender and the licensed rig/faces
must still be installed or configured separately.

Preview renders default to 50% of the configured width and height. On a
CPU-limited machine, set `preview_resolution_percent` in
`workspace\snx_config.json` to a lower integer (for example `10`) to make
preview generation faster. The fast preview uses one Eevee sample and disables
ray tracing. Set `preview_frame_step` to a positive integer greater than `1`
to render fewer frames and hold each rendered frame until the next sample;
this makes review renders faster but less smooth. Final renders always use
full resolution and every frame. The example town uses 48 crowd characters by
default; lower `crowd_count` (or set it to `0`) in the config to reduce scene
build time and memory use.

## Preview, review, render

The included town scene is an example build. Use your own original scene
script and narration for a publishable video. A word-timing file should be a
JSON list of `{ "word": "...", "start": 0.0, "end": 0.2 }` objects (or an
object with a `words` list), with time values in seconds from the start of the
rendered segment.

Build a scene independently, if desired:

```powershell
python pipelines\snx-rskill2\pipeline.py build --name my-short --scene C:\path\to\scene.py
```

Render a low-resolution preview with captions and narration:

```powershell
python pipelines\snx-rskill2\pipeline.py generate `
  --name my-short `
  --audio C:\path\to\narration.wav `
  --words C:\path\to\timeline_words.json `
  --end-frame 1093
```

The preview MP4, contact sheet, and generated `.blend` are printed by the
command. Review both the video and contact sheet. Final rendering requires the
same reviewed scene, audio, timings, frame range, and config:

```powershell
python pipelines\snx-rskill2\pipeline.py generate `
  --name my-short `
  --blend C:\path\to\the\printed\scene.blend `
  --audio C:\path\to\narration.wav `
  --words C:\path\to\timeline_words.json `
  --end-frame 1093 `
  --quality final `
  --approve-preview
```

Before a final render, the pipeline runs the Snx camera QA and 3D intersection
checks; any failure stops the render. Review the first, middle, and last frame
of each shot after rendering as required by the skill. Final MP4s are written
to `workspace\project\renders`; preview MP4s and contact sheets are written to
`workspace\project\reviews`.

Use `--start-frame` when rendering a segment from a later point in the scene.
The `--end-frame` is explicit to avoid accidentally rendering the wrong
duration. Scene duration and frame rate must match the narration word timings.

To turn a longer scene into a complete short, `render_retimed.py` samples its
entire frame range evenly into the desired output-frame count. For example,
300 output frames at 30 fps make a 10-second video. Point the renderer at a
dedicated frame folder, then assemble and join those frames with narration as
above; keep the assembly config at 30 fps and the word timings within 10
seconds.

## YouTube publishing compliance workflow

Normal preview and draft renders are unchanged. For a final publish-ready
workflow, add `--publish-ready` and the verified episode metadata flags:

```powershell
python pipelines\snx-rskill2\pipeline.py generate `
  --name my-short `
  --blend C:\path\to\scene.blend `
  --audio C:\path\to\narration.wav `
  --words C:\path\to\timeline_words.json `
  --end-frame 1093 `
  --quality final `
  --approve-preview `
  --publish-ready `
  --title "My Original Short" `
  --premise "Verified original story premise" `
  --script C:\path\to\script.txt `
  --storyboard C:\path\to\storyboard.pdf `
  --story-date 2026-12-20 `
  --watermark-reviewed `
  --creative-contribution `
  --distinct-narrative `
  --repetitive-pattern-reviewed `
  --human-review
```

This creates `workspace\project\08_ypp_evidence\` containing the production
record, clean YouTube MP4, FFprobe report, evidence index, preflight report,
and compliance markdown report. The normal `renders`/`reviews` outputs remain
separate. `--publish-ready` does not upload or submit content and does not
disable normal development rendering.

Standalone compliance commands:

```powershell
python pipelines\snx-rskill2\compliance\youtube_export.py --input source.mp4 --orientation vertical
python pipelines\snx-rskill2\compliance\export_validator.py --input clean.mp4 --width 1080 --height 1920 --fps 30 --watermark-review
python pipelines\snx-rskill2\compliance\production_record.py --episode-id ep001 --title "Episode" --blend C:\path\to\scene.blend
python pipelines\snx-rskill2\compliance\evidence_collector.py --episode-dir C:\path\to\08_ypp_evidence
python pipelines\snx-rskill2\compliance\preflight_check.py --episode-dir C:\path\to\08_ypp_evidence --script C:\path\to\script.txt --blend C:\path\to\scene.blend
```

Edit `compliance\asset_licensing_register.json` for every externally sourced
model, face, clothing, texture, animation, music, or SFX asset. Unknown or
pending assets must be resolved before publishing. The licensing workflow,
appeal guide, and appeal storyboard template are in `compliance\`.
