"""Translate approved declarative episodes into the existing story.js contract."""

import json
from pathlib import Path

from .episode import validate_episode


def generate_story_module(episode, catalog=None):
    """Return a self-contained JavaScript story module without touching live renderer files."""
    validate_episode(episode, catalog=catalog)
    data = json.dumps(episode, ensure_ascii=True, separators=(",", ":"))
    return f"""// Generated from an approved episode specification. Do not edit by hand.
// Copy into web/story.js only after review; keep the original story.js as a backup.
const EPISODE = {data};
const FPS = 30;
export const N = EPISODE.metadata.duration_frames;
export const SET = {{ id: EPISODE.assets.environment, seed: EPISODE.assets.layout_seed ?? 0 }};
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = (x) => {{ x = clamp(x); return x * x * (3 - 2 * x); }};
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const SHOT_DATA = EPISODE.shots.map((shot) => ({{
  ...shot, a: shot.start_frame, b: shot.end_frame,
  name: `${{shot.id}} - ${{shot.purpose}}`,
}}));
export const SHOTS = SHOT_DATA.map((shot) => ({{ name: shot.name, a: shot.a, b: shot.b }}));
export const BRAIN = [0, 12.4, -34];
export const HEARTP = [0, 12.4, -34];
export const NODES = [[0, 12.4, -34], [0, 12.4, -34], [0, 12.4, -34], [0, 12.4, -34]];

function shotIndexAt(frame) {{
  const f = clamp(frame, 0, N - 1);
  return Math.max(0, SHOT_DATA.findIndex((shot) => f >= shot.a && f < shot.b));
}}
export function shotAt(frame) {{
  const index = shotIndexAt(frame);
  const shot = SHOT_DATA[index];
  return {{ name: shot.name, a: shot.a, b: shot.b }};
}}
export function camAt(frame) {{
  const index = shotIndexAt(frame), shot = SHOT_DATA[index];
  const t = ease((clamp(frame, shot.a, shot.b - 1) - shot.a) / Math.max(1, shot.b - shot.a - 1));
  const c = shot.camera;
  return {{
    pos: mix(c.position, c.end_position, t),
    look: mix(c.look_at, c.end_look_at, t),
    fov: c.fov + (c.end_fov - c.fov) * t,
    roll: c.roll + (c.end_roll - c.roll) * t,
  }};
}}
export function lightFor(frame) {{
  const shot = SHOT_DATA[shotIndexAt(frame)], lt = shot.lighting;
  const elapsed = clamp((frame - shot.a) / Math.max(1, shot.b - shot.a - 1));
  return {{ preset: lt.preset, to: lt.to || null, mix: (lt.mix || 0) * elapsed, target: lt.target }};
}}
export function flashAt(frame) {{
  const shot = SHOT_DATA[shotIndexAt(frame)];
  if (shot.transition !== 'flash' || frame - shot.a >= 4) return 0;
  return 0.75 * (1 - (frame - shot.a) / 4);
}}
export function dofAt(frame) {{
  const value = SHOT_DATA[shotIndexAt(frame)].depth_of_field;
  return {{ focus: value.focus, cInf: value.cInf }};
}}
const worldDefaults = {{
  balloon: null, photos: [], thread: null,
  mind: null,
  covered: 0, reflection: 0,
}};
export function worldAt(frame) {{
  return {{ ...worldDefaults, ...SHOT_DATA[shotIndexAt(frame)].world_state }};
}}
function previousActor(index, actorId) {{
  for (let i = index - 1; i >= 0; i--) {{
    const actor = SHOT_DATA[i].blocking.find((item) => item.character === actorId);
    if (actor) return actor;
  }}
  return null;
}}
export function actorsAt(frame) {{
  const index = shotIndexAt(frame), shot = SHOT_DATA[index];
  const blend = index === 0 ? 1 : ease(clamp((frame - shot.a) / 12));
  return shot.blocking.map((actor) => {{
    const before = previousActor(index, actor.character);
    const pos = before ? mix(before.position, actor.position, blend) : actor.position;
    const seed = actor.seed ?? (actor.character === 'jun' ? 5 : 12);
    return {{
      id: actor.character, kind: 'char', pos, res: 'hi', seed,
      ground: actor.ground ?? pos[1], s: actor.scale ?? 1,
      spec: {{
        outfit: EPISODE.assets.characters.find((item) => item.id === actor.character).outfit,
        mode: actor.action, phase: actor.phase ?? frame * 0.09, expr: actor.expression,
        facing: actor.facing ?? 0, look: actor.look ?? 0, headTilt: actor.head_tilt ?? 0,
        blink: ((frame + seed * 31) % 103) < 3,
        armL: actor.left_pose, armR: actor.right_pose,
        holdL: actor.held_left, holdR: actor.held_right,
      }},
    }};
  }});
}}
export function fxAt(frame) {{
  const shot = SHOT_DATA[shotIndexAt(frame)];
  return shot.effects.filter((effect) => frame >= effect.start_frame && frame < effect.end_frame)
    .map((effect, index) => ({{
      id: `${{shot.id}}-${{effect.effect}}-${{index}}`, kind: 'fx', pos: effect.position,
      s: 1, res: 'lo', glow: effect.effect === 'glow',
      spec: {{
        fx: effect.effect,
        t: clamp((frame - effect.start_frame) / Math.max(1, effect.end_frame - effect.start_frame)),
        scale: effect.scale ?? 1, col: effect.color,
      }},
    }}));
}}
"""


def write_adapter(episode, destination, catalog=None):
    validate_episode(episode, catalog=catalog)
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(f"Refusing to overwrite adapter output: {destination}")
    destination.mkdir(parents=True)
    source_path = destination / "story.js"
    source_path.write_text(generate_story_module(episode, catalog=catalog), encoding="utf-8")
    (destination / "adapter-notes.txt").write_text(
        "This is an isolated generated story.js adapter for the existing Vintage renderer.\n"
        "It does not modify web/main.js, web/cast.js, web/paint.js, or the bundled sample.\n"
        "Review the episode specification and render a short test before replacing a project story.js.\n"
        "Audio cues are planning data; mix narration/music/SFX externally to the exact frame duration.\n",
        encoding="utf-8",
    )
    return source_path
