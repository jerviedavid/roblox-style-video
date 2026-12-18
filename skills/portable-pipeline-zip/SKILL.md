---
name: portable-pipeline-zip
description: Package one of this repository's video pipelines as a self-contained, tested ZIP for a Claude.ai chat with code execution. Use when asked to export, convert, or bundle a pipeline for Claude.ai; never assume that copying its launcher alone makes it portable.
---

# Portable video pipeline ZIP

Convert **one named pipeline at a time**. The first verified adapter is
[`pipelines/vintage/cloud/`](../../pipelines/vintage/cloud/). The other pipelines
use different renderers and must be adapted and smoke-tested separately; do
not label them supported merely because a ZIP was created.

## Conversion workflow

1. Read the selected `pipelines/<name>/pipeline.py` and README, its source
   package, license/credits, project config, and render/audio tools. List
   every path the renderer opens and every runtime command it needs. Keep
   user-authored projects and their assets separate from bundled examples.
2. Make a **portable runner** relative to the extracted ZIP root. Include the
   actual renderer, templates, bundled assets, required tools, licenses,
   dependency manifests and lockfiles, and clear instructions. Exclude
   `node_modules`, virtual environments, caches, frames, private inputs,
   credentials and generated outputs. Preserve license/attribution files.
   Never write into another pipeline or require the original repository.
3. Give the runner a `doctor` or equivalent prerequisite check, a small
   *silent* sample and a full render with optional user-supplied audio.
   Fail explicitly if a dependency, audio file or renderer capability is
   missing. Check audio length against the story clock; do not silently
   stretch or replace a recording. A copied example is not an original film.
4. Build a deterministic, small archive with safe relative entries. Extract
   into a **fresh** ignored workspace and run setup, a short video render and
   an audio render if supported. Check MP4 frame count, dimensions, duration,
   sound stream, and a frame or contact sheet. Fix actual failures before
   distributing the ZIP.
5. In the handoff explain: Claude.ai **Create and edit files** must be
   enabled; installing Node packages/Chromium and running ffmpeg requires
   sandbox support and permitted network access. Chat ZIP uploads are not
   [documented as supported](https://support.claude.com/en/articles/8241126-upload-files-to-claude);
   if rejected, use Claude Code cloud with a repository instead. Downloaded
   files are limited to 30 MB; use short frame ranges for long renders.
   Never promise the hosted environment will run a package untested there.

## Verified Vintage example

From the repository root:

```text
python pipelines/vintage/cloud/build_bundle.py
```

This writes `pipelines/vintage/vintage-claude-upload.zip`. Its extracted
`vintage-claude/runner.py` supports `doctor`, `setup`, `sample` (12 frames),
and `render` with `--start`, `--frames`, and optional `--audio`. Read
[`CLAUDE_INSTRUCTIONS.md`](../../pipelines/vintage/cloud/CLAUDE_INSTRUCTIONS.md)
before uploading. The committed ZIP and builder must be updated together
if the runner, package contents or handoff instructions change.
