# rskill1: local narrated Roblox-style pipeline

This isolated adapter applies the
[In This Town skill](../../skills/dskills/rskill1/roblox-in-this-town-main/roblox-in-this-town-main/SKILL.md)
to this repository's existing local renderer. It renders Roblox-*style*
animation, not actual Roblox Studio footage. It does not drive Studio, create
Studio places, automatically align words, or implement the original skill's
Studio-specific camera and collision checks.

## Requirements

Node.js 18+, FFmpeg and FFprobe on `PATH`, plus an original story, episode spec,
and narration audio with a matching timeline. Optional English Chatterbox
synthesis requires its separate Python dependencies and model weights; see
the [narration guide](../../examples/narration/poor-boy-treasure/README.md).
Use only authorized recordings, music and assets. Nothing is uploaded.

## Plan, review, render

Run from the repository root in PowerShell:

```powershell
node pipelines\rskill1\pipeline.mjs plan --script path\to\screenplay.txt --name my-story
# Or use --story path\to\story.json instead of --script.
```

The director writes `workspace\my-story\episode.json` and `shotlist.md`.
Review and edit the generated staging; the director does not interpret
unrestricted prose reliably. Add narration to the spec and provide audio and
a matching timeline as described in the
[narration guide](../../examples/narration/poor-boy-treasure/README.md).
Paths in the episode are resolved relative to that episode, not the workspace.

Create a **separate first-place spec** with only the intended first-place
shots and a matching recording/timeline for that portion. The adapter does
not automatically trim or verify the story's place boundaries. Check and
render this spec, then inspect the MP4, sound, captions and contact sheet and
obtain the user's approval:

```powershell
node pipelines\rskill1\pipeline.mjs check --spec path\to\first-place.json
node pipelines\rskill1\pipeline.mjs render --spec path\to\first-place.json --name my-story --stage first-place
```

After approval, check and render the separately authored full episode:

```powershell
node pipelines\rskill1\pipeline.mjs check --spec path\to\full-episode.json
node pipelines\rskill1\pipeline.mjs render --spec path\to\full-episode.json --name my-story --stage full --quality standard
```

Output is under `pipelines\rskill1\workspace\<name>\<stage>`. Existing stage
directories are never overwritten; use a new `--name` for another take.
`--workspace <directory>` selects another output workspace. `check` verifies
the narration audio and timing using the existing renderer's validator; it
does not validate visual quality. The renderer can use real word timestamps
for captions when supplied, but synthesized phrase times are not word times
and acting is not automatically anchored to individual words. Check
continuity, framing and timing manually, and disclose unresolved issues.
