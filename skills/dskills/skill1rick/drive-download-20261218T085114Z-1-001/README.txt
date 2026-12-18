# Pinoy Animated Shorts — Claude skill

Gumawa ng animated story shorts (YouTube Shorts, TikTok, Reels) para sa Pinoy audience, kasama si Claude:
idea → fact-check → Taglish script → 2D characters sa 3D na mundo (nipa hut, barrio) → boses → sound effects → final video.

Make Filipino / Taglish animated story shorts with Claude, Three.js and Remotion.

## Ano ang laman / What is inside
- `SKILL.md` — ang skill mismo (binabasa ni Claude)
- `MASTER_PROMPT.md` — i-copy at i-paste sa bagong Claude chat para simulan ang buong proseso
- `references/` — workflow, story formula, camera, checks, light, Pinoy edition (08), voice + SFX + render (09)
- `library/` — 20 kit characters + 6 Filipino characters (`PH_CAST.md`), sets, palette
- `code/` — ang studio: characters, nipa hut + barrio set, camera, checkers, render scripts, tools
  - Example video: `code/src/videos/02_fe_del_mundo` ("Basket ng Labahan", Dr. Fe del Mundo) — kumpleto ang
    picture, timing at sound-effect cues. Walang kasamang voice file (gumawa ng sarili, tingnan ang `references/09`).

## Paano i-install / How to install
1. I-download ang zip. **Claude Code:** i-unzip para ang file ay nasa
   `~/.claude/skills/pinoy-animated-shorts/SKILL.md`, tapos i-restart ang Claude Code.
   **Claude.ai:** Settings → Capabilities → ON ang "Create and edit files" → Skills → Upload skill → piliin ang zip.
2. Para mag-render sa sariling computer: Node.js LTS, Python 3.10+, ffmpeg.
3. Buksan ang `MASTER_PROMPT.md`, i-copy lahat, at i-paste sa bagong chat. Si Claude na ang gagabay step by step.

Unang render: sa `code/` folder, `npm install`, tapos double-click `render.bat` (Windows) o `render.command` (Mac).

## Credits / Licences
- Built on the "animated-shorts-kit" starter kit (characters, grocery + downtown sets, camera, checkers).
- Sound effects in `code/public/02_fe_del_mundo/sfx_sources/` are CC0 or CC BY from Openverse / Freesound.
  **CC BY sounds must be credited** where you publish — the list is in `CREDITS.md` in that folder.
- Fact used in the example: Dr. Fe del Mundo (1911–2011), National Scientist of the Philippines (1980).
