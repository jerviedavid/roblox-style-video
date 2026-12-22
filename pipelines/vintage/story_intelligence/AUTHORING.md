# Vintage Story Intelligence authoring workflow

## V3 AI production workflow

Set the optional provider environment variables before running `story-intel generate`:

```powershell
$env:VINTAGE_AI_PROVIDER = "openai-compatible"
$env:VINTAGE_AI_API_KEY = "your-key"
$env:VINTAGE_AI_BASE_URL = "https://api.openai.com/v1"
$env:VINTAGE_AI_MODEL = "gpt-4o-mini"
$env:VINTAGE_AI_TIMEOUT = "60"
$env:VINTAGE_AI_RETRIES = "2"
```

Compatible `/chat/completions` and `/embeddings` endpoints can be used. The provider implementation uses environment variables only; credentials are not stored in source or records. `--provider none` or a provider failure clearly marks deterministic fallback and does not claim that an AI call occurred.

```powershell
python pipelines\vintage\pipeline.py story-intel generate --topic "a friendship repaired by listening" --seconds 60 --seed stable-one
python pipelines\vintage\pipeline.py story-intel semantic-review path\to\episode.json
python pipelines\vintage\pipeline.py story-intel qa path\to\episode.json
python pipelines\vintage\pipeline.py story-intel preview path\to\episode.json --frames 12 --encode
```

Generated concepts and complete episodes are stored in lifecycle production directories under `workspace/planning/story-intelligence/productions/<episode-id>/`. Lifecycle approvals are explicit. The system never publishes or performs a final render automatically.


The story-intelligence tools plan stories and validate declarative episode
specifications. They do not call an AI service, write the finished script, or
edit the renderer. Pass a generated scriptwriter prompt to the AI tool you
choose, then review and validate its JSON before creating a storyboard or
renderer adapter.

## Local workflow

Run commands from the repository root:

```powershell
python pipelines\vintage\pipeline.py story-intel discover
python pipelines\vintage\pipeline.py story-intel hooks
python pipelines\vintage\pipeline.py story-intel concepts --topic "a quiet mystery about a paper boat" --seconds 60
python pipelines\vintage\pipeline.py story-intel validate path\to\episode.json --audio path\to\final-mix.wav
python pipelines\vintage\pipeline.py story-intel review path\to\episode.json
python pipelines\vintage\pipeline.py story-intel storyboard path\to\episode.json
python pipelines\vintage\pipeline.py story-intel adapt path\to\episode.json
```

`concepts` creates five concepts with different narrative engines and
scriptwriter prompts. Its output includes structured JSON and a readable
Markdown pack under `workspace/planning/story-intelligence/packs/`. `--seed`
repeats concept selection; `--seconds` accepts 15–180 seconds. Each concept is
compared against approved history, and its similarity score is advisory.

The verified catalog is
[`assets.json`](./assets.json). `discover` extracts capabilities from the live
renderer source. Review the report before using `--update-catalog`; changes to
source hashes indicate the catalog should be checked, not blindly trusted.
Use the catalog's listed cards, environments, expressions, poses, modes, props,
effects, and lighting. Local reusable sets require `assets.layout_seed` (an
unsigned 32-bit integer); keep it fixed within an episode. Stage actors near
`[0, 0, 0]` and initially frame from positive Z. Lake-specific `world_state`
fields and world props are unavailable on the reusable sets.
The renderer is portrait 9:16. Audio cues are mix instructions only; narration,
dialogue, music, and sound effects must be mixed outside the renderer.

## Episode review and approval

The JSON Schema is
[`episode.schema.json`](./episode.schema.json). Validation applies the schema's
declared constraints plus renderer-specific checks for capability identifiers,
shot timing, world-state fields, hook-payoff linkage, and audio duration. If
`ffprobe` is installed, `validate --audio` checks the final mix against the
episode length within one frame at 30 fps.

`review` returns a semantic originality comparison and editorial findings.
Similarity is an advisory signal; it is not a copyright, platform-policy, or
monetization verdict. The editorial gate flags issues but still requires human
review of story coherence, age suitability, licensing, audio quality, and
platform suitability.

Only append an episode to approved history after reviewing it:

```powershell
python pipelines\vintage\pipeline.py story-intel approve path\to\episode.json --confirm
```

If a similarity warning is intentionally accepted after human review, also
pass `--accept-similarity`. The history is stored in
[`episodes.json`](./episodes.json); each entry records narrative mechanics,
assets, emotional arc, turning points, ending, and narration/dialogue
fingerprints. Do not edit or overwrite the bundled example to add an episode.

## Storyboard and renderer adapter

The storyboard lists shot ranges, camera direction, blocking, expressions,
actions, cues, lighting, effects, transitions, and continuity. `adapt` writes a
new `story.js` and adapter notes to an isolated directory; it refuses to
overwrite an existing directory. The generated module implements the current
`main.js` import contract. It does not implement new environments, character
cards, outfits, audio playback, or unsupported transitions. Review and render a
short segment before manually adopting an adapter into a project.

Five sample concepts grounded in the discovered catalog are in
[`examples/`](./examples/).

The local renderer and portable upload are separate Vintage source-kit
versions. The portable runner selects `assets.portable.json` and
`episodes.portable.json`, discovered from the uploaded renderer; its verified
cast and scene props can differ from the local `jun`/`kito` and moon setup.
Never copy one catalog over the other without rediscovering and reviewing the
corresponding renderer source.
