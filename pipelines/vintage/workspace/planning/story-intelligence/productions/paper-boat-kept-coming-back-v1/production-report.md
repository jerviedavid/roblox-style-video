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

## Unresolved human checks

- Review final story, sparse dialogue intent, and the visual emotional interpretation.
- Mix and QA audio, then validate exact audio duration.
- Confirm audio/media licensing and platform suitability.
- Explicitly approve each lifecycle stage if desired.
- Do not run or authorize final rendering until after human approval; no final render was performed or authorized.
