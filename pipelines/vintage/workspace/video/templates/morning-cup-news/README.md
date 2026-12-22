# Morning Cup News illustrated reporting template

This is a reusable 1080 x 1920, 30 fps news-reel template based on the chip
diplomacy video. It includes a persistent **Morning Cup News** watermark,
headlines, source credits, approximate narration captions, progress bar, and
an illustrated-reconstruction label. The sample timeline and story reproduce
the previous news topic for demonstration only; replace and fact-check them
for each new production.

The `summit` scene has stylized Trump and Xi characters with independent body
movement, blinking, head motion, gestures and configurable expressions. Their
movements are illustrative, not lip-synced speech or real meeting footage.
Other reusable scenes are `fabrication`, `aiRoom`, and `diplomacy`. The
characters and scene drawing functions can also be imported from
`web/assets.js` into another canvas production.

## Create a production

From the repository root, copy the template into a **new** production folder:

```powershell
Copy-Item -Recurse pipelines\vintage\workspace\video\templates\morning-cup-news pipelines\vintage\workspace\video\productions\my-news-episode
```

1. Prepare an original, fact-checked narration spec. The previous
   `productions\g20-chip-cooperation-v1\narration-spec.json` is an example of
   the format; copy it to your new production and replace its text and IDs.
   `voiceReference` is resolved relative to the spec file; point it to a local
   voice reference you have permission to use.
2. Synthesize the narration using an existing Chatterbox environment:

   ```powershell
   & 'C:\path\to\tts\Scripts\python.exe' scripts\generate_narration.py --spec pipelines\vintage\workspace\video\productions\my-news-episode\narration-spec.json --out-dir pipelines\vintage\workspace\video\productions\my-news-episode\voice
   Copy-Item pipelines\vintage\workspace\video\productions\my-news-episode\voice\narration.timeline.json pipelines\vintage\workspace\video\productions\my-news-episode\web\timeline.json -Force
   ```

3. Replace `web/story.json` with one card per narration segment, matched by
   unique `id`. Each card has exactly two headline lines, a `source`, and one
   of the scene names above. In summit cards, optional `characters.trump` and
   `characters.xi` objects specify `expression` (`neutral`, `happy`, or
   `concerned`) and `gesture` (`idle` or `gesture`); omitted characters use
   neutral idle animation. Use expressions appropriate to the report. Optional
   `sceneOptions.line1` and `sceneOptions.line2` customize scene text where
   supported. Do not retain sample chip or AI labels for unrelated stories.
4. Inspect representative stills and render all frames. From the new production
   folder:

   ```powershell
   Set-Location pipelines\vintage\workspace\video\productions\my-news-episode
   node ..\..\render.mjs stills '0,180'
   $duration = (Get-Content web\timeline.json -Raw | ConvertFrom-Json).duration
   $lastFrame = [math]::Ceiling($duration * 30) - 1
   node ..\..\render.mjs frames "0-$lastFrame"
   ffmpeg -framerate 30 -i frames\f%04d.jpg -i voice\narration.wav -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a aac -movflags +faststart -shortest final.mp4
   ```

The renderer refuses invalid or unmatched story/timeline segments. Captions are
split into short chunks and distributed approximately across each synthesized
segment; they are not word-aligned. Review the narration, captions, factual
attribution and rendered shots before publishing. The template does not
synthesize audio or fetch reporting on its own.

Run the template checks from this folder with `node --test template.test.mjs`.
