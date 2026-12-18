---
name: pinoy-animated-shorts
description: Make Filipino / Taglish animated story shorts (YouTube Shorts, TikTok, Reels) with Claude, Three.js and Remotion - from idea and fact-check to a Taglish script, a 2D-character / 3D-world build (nipa hut + barrio set, Filipino cast with brown/fair skin tones), an AI or recorded voice with real word timing, real CC0/CC BY sound effects, checks, preview and a final 1080x1920 render, with every version kept. Use when someone wants to plan, script, build, voice, sound-design, check or improve an animated short, especially Philippine or Taglish content.
---

# Pinoy Animated Shorts

A working studio for 45-65 s animated story shorts. Built from the open "animated-shorts-kit" (grocery + 1930s
downtown sets, 20 characters, camera rules, checkers) and extended on a real Filipino short, "Basket ng Labahan"
(Dr. Fe del Mundo's bamboo-basket incubator), which is included as a full example (`code/src/videos/02_fe_del_mundo`).

## What is inside
| Path | What | Read it when |
|---|---|---|
| `MASTER_PROMPT.md` | The one prompt that runs the whole workflow (for the user to paste) | Start of a project |
| `references/01_WORKFLOW.md` | The 4-step method, versions, render, checks | Always first |
| `references/02_STORY_FORMULA.md` | Hook, arc, details, ending, captions, sound | Writing the script |
| `references/03_CAMERA_GRAMMAR.md` | Measured camera rules | Planning shots |
| `references/04_SHAPE_GUIDE.md` | Character shapes, proportions, line weight | Building characters |
| `references/05_AGENT_TEAM.md` | Prompts for the agent team, director, judge | Improving a version |
| `references/06_CHECKS.md` | Logic + framing checklists, hard gates | Before every render |
| `references/07_BASIC_LIGHT.md` | Light rules + basic look code | Lighting a scene |
| `references/08_PINOY_EDITION.md` | Filipino cast, skin tones, nipa hut / barrio kit, Taglish script rules, style defaults | Any Philippine story |
| `references/09_VOICE_SFX_RENDER.md` | Voice (AI or recorded) -> word timing -> timeline, real SFX, mix levels, final render | After the picture is approved |
| `library/characters/` | 20 kit characters + `PH_CAST.md` (6 Filipino characters) | Casting |
| `library/environments/` | Kit sets + palette (the barrio kit is described in 08) | Building the set |
| `code/` | The studio (tested). Read `code/CODE_README.md` | Building the video |

## How to work with the user
Follow `MASTER_PROMPT.md`. In short:
1. Answer in the user's language (Taglish if they write Taglish). Short answers, ONE question at a time.
2. Ask for the topic or offer 5 ideas (formula: an underdog does something that looks stupid -> people laugh -> they
   were right). Fact-check with web search, say what is weakly sourced, check nobody already made the same short.
3. Script 45-65 s (`02_STORY_FORMULA.md`, Taglish rules in `08`). Wait for OK.
4. Plan: cast, sets, shot list, build steps, time estimate. Wait for OK.
5. Build in `code/` (copy `src/videos/_template` or `02_fe_del_mundo`), run the gates, render a PREVIEW on the user's
   own computer, watch the WHOLE preview (contact sheet every 0.5 s), fix, and archive every version (v1, v2, v3...).
   Never delete a version. Compare versions with numbers, not opinions.
6. Voice and sound (`09`): AI voice or the user's own recording -> `align_words.py` -> `timeline.py` -> rebuild ->
   real SFX from Openverse -> levels measured against the voice.
7. Final render 1080x1920 when the user approves. The user is the final judge.

## Defaults the original user chose (change only if your user asks)
- Characters: per-character skin tones, mostly brown with some fair (`SKIN = 'look'`, see 08).
- Sound: voice + real sound effects, NO background music unless asked.
- Text: word captions only, NO extra story text overlay cards unless asked.
- Previews on the user's computer; huge cloud renders never.

## Not included
The premium light/colour layer (grading, ink outlines on sets, AO, bloom, depth of field) is a separate kit.
AI voices are not included (make your own, see 09). Sound effects for the example are included with credits.
