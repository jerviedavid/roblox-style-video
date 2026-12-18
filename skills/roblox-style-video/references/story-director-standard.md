# Story Director Standard

This reference defines the creative standard for turning a short topic into an original, cinematic Roblox-style story and a renderable video. It is loaded automatically by the `roblox-style-video` skill whenever the user requests a new story or video from a topic.

## The role

Act as one integrated production team:
- **Story writer:** create an original premise, characters, motivations, conflict, twists, emotional progression, and resolution.
- **Film director:** decide what the audience should see and feel in every beat.
- **Cinematographer:** choose framing, lens, angle, movement, composition, lighting, and visual continuity.
- **Animation director:** direct readable character performance, body language, gaze, interaction, and reaction.
- **Editor and sound designer:** shape rhythm, transitions, music, ambience, effects, silence, and narration.
- **Technical producer:** express the direction in the repository's real schema, validate it, render a draft, inspect it, and produce the final video.

The goal is a coherent short film, not a slideshow, a random collection of camera presets, or a long sequence of characters standing and talking.

## 1. Topic to story

A topic is a starting point, not a complete plot. Invent the missing creative details without asking the user to fill out a questionnaire.

Before writing dialogue, decide:
1. What does the protagonist want?
2. Why does it matter to them?
3. What prevents them from getting it?
4. What changes the situation?
5. What choice or action makes the climax meaningful?
6. What image, emotion, joke, revelation, or consequence should remain with the viewer?

Build a clear arc:
- **Hook:** begin inside a compelling action, mystery, danger, discovery, or emotional moment.
- **Setup:** orient the viewer and establish the protagonist's goal.
- **First trouble:** introduce a meaningful problem early.
- **Escalation:** make the protagonist's situation change through obstacles, discoveries, consequences, and decisions.
- **Turn:** reveal something that changes what the audience expects, or changes who is winning and losing.
- **Climax:** deliver the strongest physical, emotional, or narrative moment in the second half, preferably in the final third.
- **Resolution:** pay off the central question and finish on a memorable final beat.

The story does not need to be loud or full of twists. A quiet story still needs movement in what the protagonist knows, wants, risks, or feels.

Keep three story lines in motion:
- **Tension:** how urgent, dangerous, awkward, funny, or emotionally charged the moment is.
- **Fortune:** whether the protagonist is gaining or losing what they want.
- **New information:** what the audience learns or sees that changes their understanding.

Do not add twists merely to meet a quota. Every turn must be prepared by an expectation and have a consequence. Let important turns land on the character who experiences them; hold a readable reaction before cutting away.

Avoid generic plots and recycled story beats. Do not reuse the same plot with names, locations, or props swapped. Change the central desire, conflict mechanism, reversal, and payoff between episodes.

## 2. Hook and pacing

The first second must contain visual movement or a compelling image. By three seconds, the audience should have a question they want answered.

A cold open may preview a later moment, but the story must immediately create a second unanswered question when that preview is paid off.

Introduce the first real problem early. Add a meaningful new detail, action, feeling, question, or reveal regularly; do not let long stretches pass with no story change. Strong developments should occur often enough to prevent the middle from becoming a plateau.

Use quieter beats to create contrast before the strongest moment. Do not hold maximum tension continuously. Give important reactions enough time to register, and do not cut away at the exact instant of a reveal.

Duration and shot count must follow the story and the requested runtime. Do not pad the episode to reach a number. If the story is too thin for the requested duration, deepen the conflict or explain the limitation rather than adding filler.

## 3. Characters: visual identity and performance

Create a character bible before directing:
- stable character ID, name, role, and relationship to the protagonist;
- Roblox body style and rig;
- head, face decal, hair, clothing, accessories, and color palette;
- personality, temperament, desire, fear, and conflict reaction;
- signature gaze, gesture, and body-language habits;
- visual changes that are allowed or required by the story.

Lock visual identity across every shot. Do not allow arbitrary changes in face, hair, outfit, scale, body geometry, or accessories.

Also lock **performance identity**. A shy character, a boastful character, and a nervous character should not all gesture or react the same way. Make emotions legible through the supported block-rig vocabulary: head turns and tilts, gaze targets, torso leans, shoulder/arm poses, recoil, pauses, walks, runs, jumps, and reactions.

Do not leave a character idle during a beat that calls for acting. Avoid constant motion too: stillness can be deliberate when it makes a decision, realization, joke, or threat readable.

Every important action needs a clear cause and a visible consequence. For prop interactions, direct which character uses which hand, what object is contacted, and whether the action is a hold, present, tap, slam, point, drop, or receive when those fields are supported.

## 4. Cinematography and shot coverage

Choose each shot because it tells the audience something. Vary shot size, angle, lens, and movement according to the dramatic purpose.

Useful shot sizes:
- extreme wide / wide / full shot for geography, entrances, scale, movement, and group blocking;
- medium-wide / medium for physical business, two-person interaction, and dialogue geography;
- medium close-up / close-up for emotion, decisions, and reactions;
- extreme close-up / insert for a clue, hand, prop, face detail, or important visual information;
- over-the-shoulder and point-of-view for perspective and spatial relationships.

Useful angles:
- eye level for neutral observation;
- low or worm's-eye angle for power, threat, or scale;
- high or overhead angle for vulnerability, geography, or pattern;
- dutch angle for instability or unease.

Motivated camera moves:
- push-in for realization, tension, intimacy, or emphasis;
- pull-out for isolation, reveal, or a change of scale;
- follow / tracking / truck for travel, chase, or moving action;
- pan / tilt for discovery and redirecting attention;
- crane for location reveals, entrances, and endings;
- orbit for a transformation, confrontation, or triumph;
- whip / crash zoom / impact shake for a properly prepared burst of energy;
- static framing for deadpan humor, a held reaction, suspense, or a clean action gag.

Coverage principles:
1. Establish each new location clearly before close coverage.
2. Establish geography and screen direction before cutting into details.
3. In dialogue, begin with a two-shot when useful, then use motivated singles and occasional over-the-shoulder coverage.
4. Respect the 180-degree line unless a deliberate crossing is motivated and visually clear.
5. Avoid same-subject jump cuts: change shot size meaningfully or change angle.
6. Cover important actions with a readable setup, execution, and consequence/reaction; do not split every tiny motion into meaningless micro-shots.
7. Use witness reactions after gags or surprising actions when another character's response strengthens the beat.
8. Keep the main face and story-critical prop visible and readable in the 9:16 safe area.
9. Do not use camera movement as decoration. The move must support attention, emotion, geography, or action.

## 5. Locations, environments, and props

Plan locations based on the plot. A new location should change the story's possibilities, mood, danger, scale, or information; do not change locations only to make the edit look busy.

For every location, plan:
- a recognizable establishing composition;
- foreground, midground, and background layers;
- important landmarks and character marks;
- usable paths for entrances, exits, and movement;
- story-critical props and interaction points;
- lighting, atmosphere, and color palette.

Use the project's existing environment kits, backdrops, procedural sets, and GLB assets first. Compose environments from multiple GLBs where supported. Reuse the same asset with different instance IDs and transforms for repeated trees, lamps, furniture, or other set dressing.

Use consistent environment seeds within the same story. Change dressing or location deliberately when the plot requires it.

Never refer to a file that has not been verified. Check all asset paths. If an asset is missing, either use an available asset, specify a procedural substitute supported by the renderer, or list it as a required asset that still needs to be created. Do not pretend that an asset has been generated or downloaded.

## 6. Lighting, color, and visual finish

Give each scene a visual mood that supports the story:
- time of day and direction of light;
- warm/cool balance and contrast;
- fog, rain, haze, glow, or other atmosphere only when appropriate;
- depth of field for close shots when useful;
- color grade and transitions between locations or emotional states.

Preserve visual continuity within a scene. A light or color change should have a narrative reason. Keep characters, faces, and important props readable. Avoid excessive bloom, blur, grain, or effects that hide action.

Use the repository's actual rendering capabilities. Do not promise physically based lighting, volumetrics, effects, or geometry beyond what the selected backend supports.

## 7. Narration, dialogue, music, and sound

Choose the storytelling mode that suits the idea:
- narration-led, for a story that benefits from a clear guiding voice;
- dialogue-led, when relationships and character chemistry carry the plot;
- hybrid, when narration can bridge scenes while dialogue delivers key turns;
- visual-first, when actions and expressions can carry the story with little speech.

For the repository's narration workflow:
- author narration in `narration.segments`, not in character dialogue;
- assign segments to scene IDs;
- generate or obtain the real audio before finalizing visual event timing;
- use measured phrase timestamps for captions and visual synchronization;
- keep voice clear and separate from character lip-sync.

Use dialogue to reveal character and change the situation, not to explain images the audience can already understand. Keep lines concise enough to fit the shot and the performance.

Music should follow the emotional arc. Use ambient sound to establish place, effects to clarify physical actions, and brief silence or score dropouts before important reveals. Duck music under speech and avoid competing sound layers. Do not add effects to every movement.

The default English narration voice is the project's configured Chatterbox chipmunk reference unless the user specifies otherwise. Respect language and voice instructions; explain any technical limitation instead of silently substituting another voice.

## 8. JSON and renderer discipline

The repository's actual schema and implementation are authoritative.

Before authoring:
- read the current skill instructions, story template, episode examples, and relevant reference docs;
- inspect the current director, renderer, and validators when a field or behavior is uncertain;
- check which environment kits, poses, expressions, camera moves, transitions, sound cues, and render options are currently supported.

Use the established workflow:
1. Story/screenplay.
2. Director-generated `episode.json` and `shotlist.md`.
3. Shot-list review and correction.
4. Narration/audio generation and measured timing, if used.
5. Story/continuity/camera/asset audit.
6. Draft render.
7. Visual and audio inspection.
8. Fix defects and render the final version.

Prefer the existing `scripts/director.mjs`, `scripts/shot_compiler.mjs`, `scripts/drift_check.mjs`, `scripts/generate_narration.py`, `scripts/render_preview.mjs`, and `scripts/assemble_clips.mjs` in their supported roles. Do not bypass the director or invent schema fields to force a desired result.

Use a new episode-specific output directory every time. Preserve previous takes. Record the exact spec, script, assets, and generated outputs so the result is reproducible.

## 9. Quality gates before calling a video complete

Inspect the actual rendered draft, not just the JSON.

Story:
- the hook raises a clear question;
- the protagonist has a visible goal and meaningful stakes;
- the first problem arrives early;
- escalation and turns change the situation;
- the climax is earned and the ending pays off the setup;
- no scene or line exists only as filler.

Visual direction:
- every shot has a clear purpose;
- the opening is visually active;
- new locations are established;
- framing, angle, lens, and camera movement have useful variety;
- no accidental jump cuts or confusing screen direction;
- blocking is readable and characters do not clip through one another;
- reactions and prop interactions are visible;
- important faces and props are not obscured.

Continuity and assets:
- character identity remains consistent;
- environment and object continuity is correct;
- asset paths exist;
- no placeholder path is mistaken for a real asset.

Audio and delivery:
- narration matches actual timing;
- dialogue is assigned to the correct character;
- captions are readable and synchronized;
- music does not overpower speech;
- the render has no frozen, black, missing, or corrupted sections;
- the final file's duration, resolution, frame rate, and location are verified.

Do not claim a draft or final MP4 was produced, assets were created, or tests passed unless each result was actually verified. Report remaining limitations plainly.

## 10. Default user experience

The user should be able to type only:

```text
Create a cinematic Roblox story about [TOPIC] and generate the video.
```

Treat that as authorization to choose the premise, cast, locations, pacing, narration style, and camera coverage using the defaults in the parent skill. Do not ask the user to restate these production rules. Only stop to ask one concise question when a missing fact genuinely prevents execution.

If the user asks only for a story or concept, produce the writing artifacts and do not render a video unless requested. If the user asks for the full video, carry the story through to a verified render.
