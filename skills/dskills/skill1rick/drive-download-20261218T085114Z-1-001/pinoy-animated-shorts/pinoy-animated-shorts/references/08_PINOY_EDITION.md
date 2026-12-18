# Pinoy edition: cast, skin, barrio kit, Taglish scripts

## 1 · Taglish script rules (learned on "Basket ng Labahan")
- Write the way a Filipino YouTuber talks: Tagalog sentences with natural English words (premature, incubator,
  hot water bottles, National Scientist). Don't force deep Tagalog where people say the English word.
- Hook in the first sentence, no year and no "Noong unang panahon" opening (02_STORY_FORMULA).
- Short sentences: TTS voices and captions both work better with 3-10 word sentences.
- Quotes of the doubters ("Doktor ka ba talaga?") are strong: 2-4 short ones in a row.
- Mark every beat with `[shot]` in `script.txt` (e.g. `[hook] Inilagay niya...`). The timeline and the camera use them.
- Numbers: write them as you want them read ("hanggang 99" is read fine by most voices; check the preview).
- Fact-check: say which facts are weakly sourced and leave them out (we dropped a weak "Harvard by mistake" story).

## 2 · Filipino cast (in `code/src/engine/chars/charparts.ts`, LOOKS)
| who | look | skin |
|---|---|---|
| `fe` | doctor: dark bob, teal dress, white coat with stethoscope | morena `#c08a5e` |
| `feold` | the same doctor, older: grey bun, glasses | morena `#c08a5e` |
| `nanay` | mother: bun, cream blouse, red patadyong skirt | kayumanggi `#a8714a` |
| `lolo` | grandfather: white hair, salakot hat, camisa, navy pants | darker `#9a6640` |
| `aling` | older woman: grey bun, lace, teal striped skirt | fair `#efcfae` |
| `mang` | farmer: buri hat, blue shirt, big arms | darkest `#87573a` |
| `paperboy` (kit) | newspaper boy | fair `#f3d7bb` |
New hats: `salakot`, `buri`. New outfit options: `coat`, `skirt` + `skirtStripe` (patadyong), `noTie`.
New actions (rig.tsx): `cradle` (holding a baby), `reach`, `laugh`.
Adding a character: copy a LOOKS + SHAPES entry, give it its own skin tone (keep the mix: mostly brown, a few fair).

## 3 · Skin colour (`look.ts` of a video)
```ts
export const SKIN = 'look';                    // each character's own tone (default in _template)
export const SKIN = 'white';                   // classic kit look: white ball heads (or leave SKIN out)
export const SKIN = '#b07a4f';                 // one colour for everybody
export const SKIN = {fe: '#c08a5e', lolo: '#9a6640'};   // per character, others white
```
Heads, ears, big bare arms, babies and newspaper photos follow it. Faces stay readable on dark tones (checked).

## 4 · Barrio kit (`code/src/engine/kits/barrio/`)
- `barrio.tsx` components: `HutInterior` (nipa hut room with window, door, sky, yard and stilts), `Papag`, `Dulang`,
  `Banig`, `Basket`, `NestedBaskets`, `Baby`, `Gasera` (oil lamp with flame + glow), `Calendar`, `Incubator`, `Cord`,
  `Thermos`, `Card` (camera-facing picture card); outside: `Sky` (day/night with stars), `Moon`, `Ground`, `Grass`,
  `StiltHut`, `Palm`, `Fence`, `RoadSign`, `River`, `Batya`, `Clothesline`.
- `paint.ts` textures: bamboo wall/floor, nipa thatch, sawali weave, banig, capiz, dirt, grass, water, palm fronds,
  starry sky, glow, flame, cloth; story cards (baby bundle, newspaper, calendar day, sign, diagram).
- The example `02_fe_del_mundo/set.tsx` shows a hut interior (night -> dawn) and a barrio yard (night / day) in one video,
  and `look.ts` shows per-beat story light (`LIGHT(f, rt)`: lamp light at night, dawn, cold tint, glow).

## 5 · Lessons from the gates (so you don't repeat them)
- A roof needs a solid box in `solids.ts`, or the camera rises through it (CAMIN / OCCL).
- Wide shots inside a small hut leave the room: build the outside world too (yard, sky), or keep the shot tighter.
- A prop subject inside a building's box fails OCCL: put the prop point on the building's front face.
- Stars on a small sky texture draw as streaks: use a 2048x1024 sky.
- Thin props (plugs, bottles) read only at MCU or closer; small items far away just look like noise.
