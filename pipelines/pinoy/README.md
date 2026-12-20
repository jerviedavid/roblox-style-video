# Pinoy Animated Shorts pipeline

This runner uses the extracted `skills/dskills/skill1rick/drive-download-20261218T085114Z-1-001/pinoy-animated-shorts/pinoy-animated-shorts` package. It copies the supplied Remotion + Three.js studio to `pipelines/pinoy/workspace/pinoy-animated-shorts`, where your stories and assets can be edited without changing the downloaded package or the other video pipelines. Requires Python 3, Node.js/npm and, for narration timing, ffmpeg/ffprobe. Rendering uses a local browser; on Windows the runner uses an existing Playwright headless shell if present, or set `PINOY_BROWSER` to a Chromium executable. Otherwise Remotion obtains its own browser.

From the repository root in PowerShell:

```powershell
python pipelines\pinoy\pipeline.py discover
python pipelines\pinoy\pipeline.py plan --topic "a barrio mystery about a promise" --seconds 60
python pipelines\pinoy\pipeline.py setup
python pipelines\pinoy\pipeline.py sample
python pipelines\pinoy\pipeline.py new 03_my_story
python pipelines\pinoy\pipeline.py check 03_my_story
python pipelines\pinoy\pipeline.py still 03_my_story
python pipelines\pinoy\pipeline.py preview 03_my_story
python pipelines\pinoy\pipeline.py full 03_my_story
```

`sample` gates and renders the first two seconds of the **silent, placeholder** `_template` story at 540 x 960. `still` creates a frame from the selected story; `preview` renders its entire 540 x 960 composition, and `full` renders the entire 1080 x 1920 composition at 30 fps. Every render type-checks and runs the **selected story's** logic/framing gates first. Hard gate failures stop the render. Outputs are under `pipelines/pinoy/workspace/exports/`; source stories are under `pipelines/pinoy/workspace/pinoy-animated-shorts/code/src/videos/`. The workspace is ignored by git and is not reset when you rerun setup.

## Asset discovery and story planning

Run `discover` to inventory the bundled Pinoy engine before writing a script.
It reads the installed workspace if present, or the bundled studio source
without copying the package or installing dependencies. The inventory includes
supported character templates, looks, actions, expressions, environment-kit
components, example story assets, and public media.

Run `plan` before sending a script request to another AI. The planner combines
an available world, a verified kit prop/component, a relationship, conflict,
and theme into a unique concept. It avoids repeating saved concepts, including
when a seed is reused. Choose Tagalog (`--language tl`, default) or English
(`--language en`); `--topic`, `--seconds`, and `--seed` further guide the plan.
Durations are limited to 15–180 seconds.

Each plan is saved under `workspace/planning/plans/` with a concept brief,
machine-readable asset inventory, saved concept data, and a copy-ready
`script-generation-prompt.md` for an external AI. The prompt requires
frame-numbered shots, constrains the script to discovered assets, warns about
the period-specific environments, and asks for citations if the story becomes
historical, medical, or scientific.

The planner does not call an AI, create narration, edit a story, or change
render files. Review the brief and prompt, then give the prompt to your chosen
scriptwriting tool. The resulting script still needs voice alignment, a
generated timeline, and the story gates before rendering.

Edit your story's `timeline.ts`, `stage.ts`, `takes.ts`, `set.tsx`, and `look.ts`. The starter's timeline and captions are placeholders and must be replaced for a real production. To synchronize a Tagalog narration, save a `[shot]`-marked `script_vo.txt` in the story folder and a normalized `voice.wav` in `code/public/<id>/`. From the copied `code/` directory, install the optional audio tooling in a separate Python environment and generate the timeline:

```powershell
$env:VIDEO = '03_my_story'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\engine\tools\align_words.py src\videos\03_my_story\script_vo.txt public\03_my_story\voice.wav public\03_my_story\words.json tl medium
.\.venv\Scripts\python.exe src\engine\tools\timeline.py src\videos\03_my_story\script_vo.txt public\03_my_story\words.json public\03_my_story\voice.wav src\videos\03_my_story\timeline.ts
```

The first alignment run downloads a Whisper model. Set `AUDIO.voice` in the story's `set.tsx` to `'03_my_story/voice.wav'` and adjust shot/word references if the gates flag them. The supplied [voice and SFX workflow](../../skills/dskills/skill1rick/drive-download-20261218T085114Z-1-001/pinoy-animated-shorts/pinoy-animated-shorts/references/09_VOICE_SFX_RENDER.md) covers loudness, cue placement, and optional sounds. Attribute any CC BY audio you use. The example `02_fe_del_mundo` is not a finished narrated release: its voice is not included.
