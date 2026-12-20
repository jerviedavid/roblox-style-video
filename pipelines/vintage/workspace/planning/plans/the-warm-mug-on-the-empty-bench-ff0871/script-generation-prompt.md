# Prompt for the external scriptwriting AI

Write the spoken narration and a frame-aware shot plan for the approved concept below. Do not generate or edit renderer code.

## Approved concept

- Title: The Warm Mug on the Empty Bench
- Theme: honesty — saying the thing both friends are avoiding
- Logline: At the quiet path with the distant houses behind it, Kito and Jun follow a warm mug while they face this conflict: Kito pretends everything is fine instead of telling Jun what is wrong.
- Audience/topic lens: two friends uncovering a promise
- Hook: A glowing image of a warm mug appears on the bench just as the park goes quiet.
- Conflict: Kito pretends everything is fine instead of telling Jun what is wrong.
- Reversal: The mug is not a prize to find; it recalls the quiet company one friend had mistaken for nothing.
- Reveal: The little image brightens when one friend makes room for the other, just as a friend once did for them.
- Payoff: The image fades, but the friends stay and share the quiet bench.
- Approved visual motif asset: mug effect card

## Asset inventory from the actual Vintage renderer

```json
{
  "pipeline": "Vintage 2D Animation",
  "source_of_truth": [
    "pipelines/vintage/workspace/video/web/cast.js",
    "pipelines/vintage/workspace/video/web/toonbase.js",
    "pipelines/vintage/workspace/video/web/main.js"
  ],
  "characters": {
    "available_templates": [
      "jun",
      "kito"
    ],
    "customization": "The renderer supports custom color palettes and styling through web/cast.js; new cast designs require implementation work."
  },
  "expressions": [
    "neutral",
    "stern",
    "grin",
    "laugh",
    "whistle",
    "nervous",
    "shock",
    "relief",
    "relief_open",
    "dazed",
    "pained",
    "smile",
    "smile_closed",
    "lick",
    "sad",
    "sadlook",
    "hope",
    "soft",
    "closed"
  ],
  "character_poses": [
    "hang",
    "string",
    "stringLow",
    "clutch",
    "heart",
    "reach",
    "photo",
    "open",
    "seat",
    "up",
    "wave",
    "hip",
    "cheek",
    "sad"
  ],
  "held_props": [
    "photo"
  ],
  "effect_cards": [
    "burst",
    "puff",
    "stars",
    "sparkle",
    "dream",
    "rain",
    "heart",
    "crack",
    "mug",
    "sunny",
    "shield",
    "leaf",
    "glow"
  ],
  "existing_environment": [
    "grassy park and flower beds",
    "lakeshore and open water",
    "stone shoreline and paved paths",
    "wooden bench and lampposts",
    "wooden pier",
    "trees, bushes, distant hills, and small houses"
  ],
  "production_limits": [
    "The set is a single built-in lakeside park; other locations require custom environment work.",
    "The listed characters, poses, props, and effect cards are renderer capabilities, not separate downloadable image/model files.",
    "Do not assume an unlisted prop or character exists. Mark requested additions as custom work.",
    "Use the existing 9:16, 1080 x 1920, 30 fps composition unless the brief explicitly changes it."
  ]
}
```

## Deliverables

1. A distinct, original narration of about 166 spoken words for 45 seconds at roughly 3.7 words per second. Start with a visual hook; build through setup and escalating actions; land the reversal and emotional payoff cleanly. Write natural spoken English with no production directions mixed into the narration.
2. A shot table that covers frames 0-1349 at 30 fps. Use one row per sentence or compact phrase. Include frame range, narration words, visible action, character pose/expression, camera size/move, lighting, and optional SFX cue. Frame 0 must already show the hook.
3. Keep the plot specific to these two friends and this unusual visual event. Avoid generic moralizing, familiar fable retreads, borrowed/copyrighted characters, and endings that merely explain the theme.

## Asset constraints

- Use only the listed character templates, existing lakeside park locations, supported poses, expressions, props, and effects.
- Never claim an unlisted object, character, or location is already available. If essential, mark it **CUSTOM ASSET REQUIRED** in the shot table and suggest a listed-asset alternative.
- Keep the story visually understandable without captions and avoid dialogue-dependent visual beats.
- Do not write code or change the approved concept, motif, or twist.

Return the narration first, then the frame-numbered shot table, then a short list of any custom assets (write “None” if none).
