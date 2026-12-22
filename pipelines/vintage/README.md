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
python pipelines\vintage\pipeline.py discover
python pipelines\vintage\pipeline.py plan --topic "a friendship tested by a strange promise" --seconds 60
python pipelines\vintage\pipeline.py sample
```

## Asset discovery and story planning

Start with `discover` to inventory the Vintage renderer's real built-in cast,
expressions, poses, held props, effect cards, and existing lakeside environment.
It reads the isolated project source (or the bundled kit if the project has not
been copied yet) and writes
`workspace/planning/asset-inventory.json`.

Run `plan` before asking another AI to write narration. It combines a theme,
character conflict, unusual visual motif, and an existing location into a
distinct concept. It checks previously generated plans so repeated seeds still
produce a new concept. The optional `--seed` makes a run reproducible when
there is no saved-plan collision; `--topic` guides the subject without
overriding the asset constraints. `--seconds` accepts 15–180 seconds.

Each run creates a new folder under `workspace/planning/plans/` containing:

- `story-brief.md`: logline, originality anchors, frame-based beat outline, and
  ready-vs-custom asset readiness.
- `asset-inventory.json`: machine-readable capabilities discovered from the
  renderer source.
- `script-generation-prompt.md`: copy-ready instructions for an external AI,
  including the full inventory and rules against inventing unavailable assets.
- `story-brief.json`: saved concept data used to avoid repeating past plans.

The planner does not call an AI service, write the narration, or change the
renderer's story files. Review the brief and pass the prompt to the AI tool you
choose; if its script requests a new character, location, or prop, it must mark
that as custom work or use an available alternative.

## Story intelligence and episode planning

For a richer story workflow, use `story-intel`. It generates five materially
different concepts from verified Vintage capabilities, compares them with
approved episode history, supplies external-scriptwriter prompts, validates
episode JSON, and exports a shot-by-shot storyboard plus an isolated renderer
adapter. It does not call an AI service or edit renderer code.

```powershell
python pipelines\vintage\pipeline.py story-intel discover
python pipelines\vintage\pipeline.py story-intel hooks
python pipelines\vintage\pipeline.py story-intel concepts --topic "a gentle mystery about a paper boat" --seconds 60
python pipelines\vintage\pipeline.py story-intel validate path\to\episode.json --audio path\to\final-mix.wav
python pipelines\vintage\pipeline.py story-intel review path\to\episode.json
python pipelines\vintage\pipeline.py story-intel storyboard path\to\episode.json
python pipelines\vintage\pipeline.py story-intel adapt path\to\episode.json
```

V3 additionally adds a configurable OpenAI-compatible AI provider, AI concept/episode expansion, dependency-free or embedding semantic originality reports, production lifecycle records, QA reports, isolated preview renders, and explicit approval stages. AI provider credentials remain in environment variables. No provider call or successful preview is inferred when fallback or an error occurs.

Local `story-intel generate` now assembles a seeded layout from reusable
set pieces. It picks a different set from the last episode saved in the same
production root unless you pin one with `--environment`. The starting
sets are `city` (downtown plaza), `home` (living room), `street` (residential
sidewalk), and `hospital` (waiting room). Use `lakeside_park` to opt back into
the original lake and cast. The older `plan` command still targets the lake.

```powershell
python pipelines\vintage\pipeline.py story-intel generate --seconds 30 --provider none
python pipelines\vintage\pipeline.py story-intel generate --environment hospital --seed waiting-room-01 --seconds 30 --provider none
```

New sets draw from Mira, Sol, Penny, and Ren. You can reuse those cards in
episode JSON by setting a character's `id` and `outfit` to the same card ID.
The `book`, `clipboard`, and `letter` are reusable held props: declare them in
`assets.props` and assign one with `held_left` or `held_right` in shot blocking.
Keep an episode's `assets.environment` and `assets.layout_seed` to render
the same layout again. To build a new variant of the same set, change the seed.
These new sets and cards are currently local-only; the existing portable ZIP
still uses its own lake-based kit.

For illustrated news reels, the separate
[`Morning Cup News` template](workspace/video/templates/morning-cup-news/README.md)
provides a branded watermark, reusable reporting scenes and animated Trump and
Xi character illustrations. Copy it into a new production before authoring.

See [`story_intelligence/AUTHORING.md`](story_intelligence/AUTHORING.md) for
the approval workflow and capability limits. The JSON Schema, machine-readable
asset catalog, approved history, and five catalog-grounded example concepts
are in `story_intelligence/`. Similarity results are advisory, not a copyright
or monetization verdict. Narration, dialogue, music, and sound effects remain
external mix cues.

If the included plugin or project is absent, setup extracts the plugin into
`pipelines/vintage/workspace/plugin` and scaffolds
`pipelines/vintage/workspace/video`. Setup installs the project's npm
dependencies and browser as needed. It then renders the first 60 frames (2
seconds) of the bundled example to
`pipelines/vintage/workspace/video/out/vintage-sample.mp4`.
This short clip is silent. The local renderer's included story is 1,358 frames
(45.27 seconds at 30 fps); the separately packaged portable plugin example is
1,963 frames (65.43 seconds). These are different source-kit versions and are
not interchangeable durations. `sample --frames` renders only the requested
leading frames and does not replace the bundled story source.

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
After rendering and encoding, it prints the total elapsed time and saves the
exact seconds and readable duration in
`pipelines/vintage/workspace/video/out/vintage-video.render.json`. This timing
covers frame rendering and video encoding, but not setup or dependency
installation. The portable cloud runner records the same timing beside its
output video.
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
after changing the portable runner, instructions, or story-intelligence
package. For other pipelines, follow the
[portable packaging skill](../../skills/portable-pipeline-zip/SKILL.md);
they are not automatically portable.
