# Production report

## Commands executed

1. `python pipelines\vintage\pipeline.py story-intel discover --output ...\capability-discovery.json`
   - Result: live catalog matched all tracked capabilities except stale hashes.
2. `python pipelines\vintage\pipeline.py story-intel discover --update-catalog`
   - Result: tracked source hashes refreshed after capability comparison.
3. `python pipelines\vintage\pipeline.py story-intel validate ...\episode.json`
   - First run: blocked by stale catalog source hashes, then by an undeclared reflection requirement.
   - Final result: valid; 1,800 frames; 60 seconds.
4. `python pipelines\vintage\pipeline.py story-intel review ...\episode.json`
   - Result: `pass_with_manual_review`; hook 100/100; originality 13% against the approved moon episode.
5. `python pipelines\vintage\pipeline.py story-intel semantic-review ...\episode.json`
   - Result: `no_high_similarity_match`; combined semantic/originality score 30%; dependency-free term vector.
6. `python pipelines\vintage\pipeline.py story-intel qa ...\episode.json`
   - Result before preview: 17 pass, 0 warning, 0 fail.
7. `python pipelines\vintage\pipeline.py story-intel preview ...\episode.json --frames 1800 --encode`
   - First run: renderer dependency was absent; the isolated preview path had no Playwright package.
   - Dependency restored with the Node-installed npm CLI and the package lock; preview retried.
   - First completed preview was visually inspected; the opening boat and reveal endpoint needed clearer framing.
   - Episode framing was corrected, and the full preview was regenerated.
   - Final result: 1,800-frame, 60-second MP4; preview QA 18 pass, 0 warning, 0 fail.
8. `python pipelines\vintage\pipeline.py story-intel qa ...\episode.json --preview ...\preview.mp4`
   - Final result: pass; 18 pass, 0 warning, 0 fail.
9. `python -m unittest pipelines.vintage.tests.test_render_timing pipelines.vintage.tests.test_story_intelligence -v`
   - Result: 19 tests passed.
10. `python scripts\generate_narration.py --spec ...\narration-spec.json --out-dir ...\narration-take2`
    - Result: seven Chatterbox 0.1.7 phrases cloned from `C:\Users\Jervie\roblox-style-video\assets\library\narration_voice\chipmunk.wav`.
    - Narration: 143 authored words; 59.530 seconds including pauses.
    - Final segment begins at 50.290 seconds, aligned with the visible thread release at frame 1510.
11. `python -I ...\tools\words.py ...\narration.wav ...\words-raw.json en`
    - Result: actual word timings extracted with faster-whisper; Jun/Kito names and punctuation corrected against the authored narration without changing timestamps.
12. `python ...\tools\captions.py ...\words.json ...\captions.ass`
    - Result: 61 caption chunks and 143 word-highlight events.
13. `python ...\tools\srt.py ...\words.json ...\subtitles_en.srt`
    - Result: 18 sentence-sized SRT cues.
14. `ffmpeg ... subtitles=captions.ass ... loudnorm ...`
    - Result: full narrated and subtitled H.264/AAC video.
15. `python -m unittest tests.narration_tests -v`
    - Result: 6 tests passed.

## Final deliverables

- Video: `pipelines/vintage/workspace/video/productions/vintage-paper-boat-keft-coming-back-v1/the_paper_boat_that_kept_coming_back_final.mp4`
- Voice: `pipelines/vintage/workspace/video/productions/vintage-paper-boat-keft-coming-back-v1/narration-take2/narration.wav`
- Timeline: `pipelines/vintage/workspace/video/productions/vintage-paper-boat-keft-coming-back-v1/narration-take2/narration.timeline.json`
- Burned-caption source: `pipelines/vintage/workspace/video/productions/vintage-paper-boat-keft-coming-back-v1/narration-take2/captions.ass`
- Upload captions: `pipelines/vintage/workspace/video/productions/vintage-paper-boat-keft-coming-back-v1/narration-take2/subtitles_en.srt`
- Final QA contact sheet: `pipelines/vintage/workspace/video/productions/vintage-paper-boat-keft-coming-back-v1/final-contact-sheet.jpg`

## Final video QA

- 1080 x 1920, 30 fps, 1,800 frames, exactly 60.000 seconds.
- H.264 picture; AAC narration at 48 kHz.
- Integrated loudness: -16.1 LUFS; true peak: -1.9 dBFS.
- Actual final contact sheet inspected: captions remain readable across the hook, reveal, release, and ending.
- No black intervals or frozen intervals detected.
- SHA-256: `23AB90CEA485BA9F04FB523FFE8162F0635C5BE891CB60F01115A209042344A8`.
- The user explicitly authorized the full narration and subtitle render on 2026-12-21; no earlier final-render authorization was assumed.
