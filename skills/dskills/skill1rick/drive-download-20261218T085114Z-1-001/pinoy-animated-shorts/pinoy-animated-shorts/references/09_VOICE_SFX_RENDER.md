# Voice -> timing -> sound effects -> final render

All commands run in the `code/` folder. `<id>` = your video folder name (e.g. `03_my_story`).
PowerShell: set the video with `$env:VIDEO='<id>'` first; bash: put `VIDEO=<id>` before the command.

## 1 · The voice
Any of these, saved as `public/<id>/voice.wav` (or .mp3 converted to wav):
- **Your own voice** (phone or mic). Read the script calmly, short pauses between beats.
- **An AI voice that speaks Tagalog.** Pick a voice NATIVE to Tagalog (a foreign voice keeps its accent).
  The example used vidIQ's Tagalog voice "Kuya Pedro Penduko" (ElevenLabs library); ElevenLabs, HeyGen and others
  work too. Kokoro (free, local) has NO Tagalog. Check the voice service's terms before you publish.
- Generate one line per beat if the service allows it (it gives you each line's start time as a cross-check).

Too long? Speed up gently (max ~1.10x) and normalise loudness:
```
ffmpeg -i raw.mp3 -af "atempo=1.10,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -ac 1 public/<id>/voice.wav
```
The example: 71.7 s raw -> 65.2 s at 1.10x.

## 2 · Word timing (real, from the voice)
1. `script_vo.txt` = the script with `[shot]` markers and NO times (`[hook] Inilagay niya ...`).
2. Word times, Whisper finds the time and the SCRIPT keeps the spelling (captions never show Whisper's guesses):
   ```
   pip install -r requirements.txt          # once (faster-whisper + numpy); first run downloads the model
   python src/engine/tools/align_words.py src/videos/<id>/script_vo.txt public/<id>/voice.wav public/<id>/words.json tl medium
   ```
   `tl` = Tagalog. It prints how many words matched (the example: 156 of 156).
3. Timeline: `python src/engine/tools/timeline.py src/videos/<id>/script_vo.txt public/<id>/words.json public/<id>/voice.wav src/videos/<id>/timeline.ts`
   (Windows: set `PYTHONUTF8=1` first if the script has "…" or other special letters.)
4. Run the gates again: every `T('shot','word')` / `W(...)` in stage.ts / takes.ts must still find its word.
5. In `set.tsx`: `export const AUDIO = {voice: '<id>/voice.wav', bed: null};`

## 3 · Real sound effects (no synthesis)
Sources: Openverse (CC0 / CC BY, mostly Freesound). No account needed.
```
python src/engine/tools/openverse_sfx.py <id> "rooster crow" --list          # read the titles first
python src/engine/tools/openverse_sfx.py <id> "rooster crow" rooster-crowing --pick 1
```
Files go to `public/<id>/sfx_sources/` with `CREDITS.md`. **Credit every CC BY sound where you publish.**

Place them with a cue script: copy `src/videos/02_fe_del_mundo/sfx_cues.py`, change `ID`, the sound names and the
"story accents" block. `T(shot, word)` gives the real time of a word, so a sound lands ON its word.
`python src/videos/<id>/sfx_cues.py --gaps` lists the pauses in the narration (best spots under a voice).
Run it to write `public/<id>/sfx.wav`, then `AUDIO.bed = '<id>/sfx.wav'`.

What the example places (65 s, 29 cues + 30 cricket chirps): crickets under night scenes, a whoosh on a location cut,
basket creaks when baskets appear, pops per bottle, water slosh, a small crowd laugh after a doubter's line, cold wind
under the cold beat, page turns on calendar flips, a rooster at dawn IN A PAUSE, a sparkle on "mainit", baby coo,
a bass hit + sparkle on the big reveal, river ambience at the end, a splash on the last word.

Levels (measure, you cannot trust your eyes): loudest 50 ms of the SFX vs the voice around it.
Target: accents 7-14 dB under the voice, ambience 20-28 dB under. The example ended at accents 6.5-16 dB (median 11.6),
ambience 23-27 dB, the final mix -16 LUFS, peak -2.4 dB. Ducking: SFX drop up to 5 dB while the voice speaks.
Watch out: a slice that starts before the real sound is silent (anchor by the loudest moment instead), and a loud hit
ON a key phrase competes with the words (lower it or move it into a pause).

Music: off by default (the original user preferred voice + SFX). If your user wants it, offer it ONCE.

## 4 · Preview, check, final
```
npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/gates.ts          # must say GATES: PASS hard=0
npx remotion render src/index.ts Preview out/<id>_v3_preview.mp4 --codec h264 --concurrency=4
ffmpeg -i out/<id>_v3_preview.mp4 -vf "fps=2,scale=135:-1,tile=16x8" -frames:v 1 out/sheet.jpg   # watch ALL of it
ffmpeg -i out/<id>_v3_preview.mp4 -af ebur128=peak=true -f null -                                  # loudness
npx remotion render src/index.ts Video out/<id>_FINAL_1080x1920.mp4 --codec h264 --crf 18 --concurrency=4
```
Windows: `render.bat` does checks + preview or Full HD with a double-click.
Stills of chosen moments (fast A/B previews): `node src/engine/tools/stills.mjs out/stills 1.5,23.0,56.6`.

## 5 · Versions
After every approved step copy the story folder (and the audio + a NOTES.md with the numbers) to `versions/vN/`.
Never delete one. Compare versions in a table: length, gates, loudness, levels, what changed.
