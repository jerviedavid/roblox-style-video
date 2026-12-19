// The Moon That Followed Us: frame-driven scene and character animation (30 fps).
const BASE_N = 1650;
export const N = 1358;
const BASE_FRAME = (f) => f * BASE_N / N;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const L3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const seg = (f, a, b) => clamp((f - a) / (b - a));
const sway = (f) => 0.035 * Math.sin(f * 0.08);

export const BRAIN = [0, 12.4, -34];
export const HEARTP = [0, 12.4, -34];
export const NODES = [[0, 12.4, -34], [0, 12.4, -34], [0, 12.4, -34], [0, 12.4, -34]];

const BASE_SHOTS = [
  { name: 'A The moon appears', a: 0, b: 180 },
  { name: 'B The moon follows', a: 180, b: 360 },
  { name: 'C The nearby trees', a: 360, b: 510 },
  { name: 'D The silver path', a: 510, b: 720 },
  { name: 'E Behind the cloud', a: 720, b: 840 },
  { name: 'F The real reflection', a: 840, b: 1110 },
  { name: 'G A wave to the moon', a: 1110, b: 1390 },
  { name: 'H The water winks', a: 1390, b: 1650 },
];
const baseShotAt = (f) => BASE_SHOTS.find((s) => f >= s.a && f < s.b) || BASE_SHOTS[BASE_SHOTS.length - 1];
export const SHOTS = BASE_SHOTS.map((s) => ({
  ...s,
  a: Math.round(s.a * N / BASE_N),
  b: Math.round(s.b * N / BASE_N),
}));
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f < s.b) || SHOTS[SHOTS.length - 1];

export function camAt(f) {
  f = BASE_FRAME(f);
  const s = baseShotAt(f).name[0];
  if (s === 'A') {
    const t = ease(seg(f, 0, 180));
    return { pos: L3([0.6, 2.2, 6.4], [0.9, 2.4, 5.8], t), look: L3([0, 2.5, -10], [0, 2.8, -12], t), fov: 52, roll: 0 };
  }
  if (s === 'B') {
    const t = ease(seg(f, 180, 360));
    return { pos: L3([2.0, 2.5, 3.5], [4.1, 2.4, -8.5], t), look: L3([0, 1.8, -3], [3.1, 2.0, -13], t), fov: 45, roll: 0 };
  }
  if (s === 'C') {
    const t = ease(seg(f, 360, 510));
    return { pos: L3([5.4, 2.1, 0.8], [4.0, 2.5, -4.3], t), look: L3([2.0, 2.3, -9], [1.2, 3.8, -23], t), fov: 42, roll: 0 };
  }
  if (s === 'D') {
    const t = ease(seg(f, 510, 720));
    return { pos: L3([4.4, 3.5, -7.5], [3.2, 3.5, -10.5], t), look: L3([1.2, 2.8, -23], [0, 11.6, -34], t), fov: 48, roll: 0 };
  }
  if (s === 'E') {
    const t = ease(seg(f, 720, 840));
    return { pos: L3([0.2, 11.6, -19], [0, 12.2, -20], t), look: [0, 12.4, -34], fov: 40, roll: 0 };
  }
  if (s === 'F') {
    const t = ease(seg(f, 840, 1110));
    return { pos: L3([2.5, 3.3, -10], [2.2, 3.0, -11.5], t), look: L3([0, 10.4, -31], [0, 10.8, -32], t), fov: 46, roll: 0 };
  }
  if (s === 'G') {
    const t = ease(seg(f, 1110, 1390));
    return { pos: L3([5.1, 2.0, -12.0], [4.0, 2.0, -12.8], t), look: L3([3.2, 1.9, -15.0], [3.1, 2.2, -15.5], t), fov: 38, roll: 0 };
  }
  const t = ease(seg(f, 1390, 1650));
  return { pos: L3([2.2, 2.7, 1.5], [0.4, 3.3, 3.6], t), look: L3([1.5, 5.1, -22], [0.2, 6.7, -28], t), fov: 48, roll: 0 };
}

export function lightFor() {
  return { preset: 'night', target: [0, 0, -8] };
}

export const flashAt = () => 0;
export function dofAt() {
  return { focus: 12, cInf: 0 };
}

export function worldAt(f) {
  f = BASE_FRAME(f);
  const s = baseShotAt(f).name[0];
  const boats = [];
  if (f >= 510) {
    const drift = seg(f, 510, 900);
    for (let i = 0; i < 3; i++) {
      const z = -8.5 - i * 2.4 - drift * (2.4 + i * 0.4);
      if (f < 1510) boats.push([0.3 + i * 0.22, 0.1, z, 0.18 * Math.sin(f * 0.04 + i), 0.9 - 0.08 * i]);
    }
  }
  const cover = s === 'E' ? Math.sin(Math.PI * seg(f, 726, 834)) : 0;
  const reveal = s === 'D' ? seg(f, 550, 595)
    : s === 'E' ? 1 - cover
      : s === 'F' || s === 'G' || s === 'H' ? 1 : 0;
  return {
    balloon: null,
    photos: boats,
    thread: null,
    mind: { links: [0, 0, 0, 0], dots: false, glow: 0.95 },
    covered: cover,
    reflection: reveal,
  };
}

function actor(id, outfit, pos, spec, extra = {}) {
  return { id, kind: 'char', pos, res: 'hi', seed: spec.seed, ...extra, spec: { outfit, ...spec } };
}
const positions = (f) => {
  const t = ease(seg(f, 180, 510));
  return {
    jun: [lerp(-0.42, 2.72, t), lerp(0, 0.4, t), lerp(0.3, -13.6, t)],
    kito: [lerp(0.42, 3.62, t), lerp(0, 0.4, t), lerp(0.3, -13.6, t)],
  };
}
const blink = (f, seed) => ((f + seed * 31) % 103) < 3 ? 1 : 0;

export function actorsAt(f) {
  f = BASE_FRAME(f);
  const s = baseShotAt(f).name[0];
  const p = positions(f);
  const walking = s === 'B' || s === 'C';
  const nearPier = { jun: [2.72, 0.4, -13.6], kito: [3.62, 0.4, -13.6] };
  const P = s === 'A' ? { jun: [-0.42, 0, 0.3], kito: [0.42, 0, 0.3] } : (s === 'B' || s === 'C') ? p : nearPier;
  const lookingUp = s === 'A' || s === 'C' || s === 'D' || s === 'F' || s === 'H';
  const junExpr = s === 'G' ? 'smile_closed' : s === 'H' ? 'grin' : 'soft';
  const kitoExpr = s === 'G' || s === 'H' ? 'grin' : 'soft';
  const jun = actor('jun', 'jun', P.jun, {
    seed: 5, mode: s === 'A' ? 'bench' : walking ? 'march' : 'stand',
    phase: f * 0.09, side: walking ? 1 : 0, stride: 0.75,
    expr: junExpr, facing: s === 'G' ? 0.5 : 0, look: lookingUp ? 0.2 : 0,
    blink: blink(f, 5), armL: s === 'A' ? 'seat' : 'hang',
    armR: s === 'G' || s === 'H' ? 'wave' : s === 'A' ? 'up' : 'hang',
    headTilt: s === 'A' ? -4 : 0,
  }, { f, ground: s === 'A' ? 0 : 0.4 });
  const kito = actor('kito', 'kito', P.kito, {
    seed: 12, mode: s === 'A' ? 'bench' : walking ? 'march' : 'stand',
    phase: f * 0.09 + 1, side: walking ? 1 : 0, stride: 0.72,
    expr: kitoExpr, facing: s === 'G' || s === 'H' ? -0.35 : 0, look: lookingUp ? 0.2 : 0,
    blink: blink(f, 12), armL: s === 'A' ? 'seat' : 'hang',
    armR: s === 'A' || s === 'C' || s === 'D' || s === 'F' ? 'up' : 'hang',
    headTilt: s === 'C' ? -3 : 0,
  }, { f, ground: s === 'A' ? 0 : 0.4 });
  return [jun, kito];
}

export function fxAt(f) {
  f = BASE_FRAME(f);
  const s = baseShotAt(f).name[0];
  if (s !== 'H' || f < 1440) return [];
  const t = (f % 48) / 48;
  return [{
    id: 'waterwink',
    kind: 'fx',
    pos: [0.35, 0.3, -14],
    s: 0.55,
    res: 'lo',
    glow: 1,
    spec: { fx: 'sparkle', t },
  }];
}
