// "Basket ng Labahan" (Dr. Fe del Mundo) staging: who / what is where per frame.
// Two locations: the nipa hut interior at the origin (night -> dawn -> morning) and the barrio yard / river around X0 (night / day).
import {TOTAL, shotAt, W, cl, ease, pop, type V3} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};

export const X0 = 60;                                   // barrio centre (exterior)
export const BK: V3 = [0.15, 0.35, -0.95];              // big basket base (on the papag)
export const SM0: V3 = [0.78, 0.35, -0.95];             // small basket before it is nested
export const SMN: V3 = [BK[0], BK[1] + 0.05, BK[2]];    // small basket nested
export const BABY_IN: V3 = [BK[0], BK[1] + 0.29, BK[2] + 0.02];
export const FE: V3 = [-0.65, 0, -0.85], NA: V3 = [1.45, 0, -0.75];
export const FE_PLUG: V3 = [1.0, 0, -1.93];
export const MACHINE: V3 = [1.95, 0, -1.4];
export const GASERA: V3 = [-1.1, 0.4, -1.75], THERMOS: V3 = [-0.68, 0.4, -1.75];
export const PAPAG: V3 = [0.4, 0, -0.95], DULANG: V3 = [-0.9, 0, -1.75];
export const CAL: V3 = [0.95, 1.3, -2.15];
export const DIAG: V3 = [0.95, 1.2, -1.75];
export const FLOORPLUG: V3 = [1.05, 0.03, -1.5];
export const BATYA: V3 = [X0, 0, 6.6];
export const DAYS = ['LUNES', 'MARTES', 'MIYERKULES', 'HUWEBES', 'BIYERNES', 'SABADO', 'LINGGO'];

export type Loc = 'hut' | 'barrio';
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number;
  loc: Loc; night: number;                                  // 1 = night, 0 = day (drives sky / windows / light)
  dawn: number;                                              // hut window: 0 night .. 1 morning
  baby?: {p: V3; mode: 'held' | 'lying'; mood: 'sleep' | 'cold' | 'happy'; holder?: string};
  bk: {pop: number; small: V3; bottles: number[]; glow: number};
  lamp: number; cal: string; machine: boolean; cover: number; plug?: 'hand' | 'floor'; diagram: number;
  paper?: {holder: string}; laundry: boolean};

const P = (who: PersonP['who'], p: V3, o: Partial<PersonP> = {}): PersonP => ({who, p, act: 'idle', expr: 'neutral', ...o});
const lerpV = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
/** talking window: from word a (local frame) until word b (or the end) */
const talkIn = (lf: number, a: number, b = 1e9) => lf >= a && lf < b;

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, n = s.name, Pp: PersonP[] = [];
  const st: Stage = {people: Pp, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 0, nStoryCars: 0,
    loc: 'hut', night: 1, dawn: 0, bk: {pop: 1, small: SMN, bottles: [1, 1, 1, 1], glow: 0}, lamp: 1, cal: DAYS[0], machine: false, cover: 0, diagram: 0, laundry: false};
  const babyIn = (mood: 'sleep' | 'cold' | 'happy') => { st.baby = {p: BABY_IN, mode: 'lying', mood}; };
  switch (n) {
    case 'hook': {   // flash-forward: she lowers the baby into the finished basket
      const r = W('hook', 'sa'), k = ease((lf - r) / 16);
      Pp.push(P('fe', FE, {...seq(lf, [[0, 'cradle', 'neutral'], [r - 4, 'reach', 'neutral']], 8), gaze: [BK[0], 0.6, BK[2]]}));
      Pp.push(P('nanay', NA, {act: 'idle', expr: 'worried', gaze: [BK[0], 0.6, BK[2]]}));
      st.baby = k <= 0 ? {p: [FE[0], 0.6, FE[2]], mode: 'held', mood: 'sleep', holder: 'fe'} : {p: lerpV([FE[0] + 0.25, 0.6, FE[2]], BABY_IN, k), mode: k < 0.6 ? 'held' : 'lying', mood: 'sleep'};
      break; }
    case 'barrio': st.loc = 'barrio'; st.night = 1; break;
    case 'saksakan': {
      st.machine = true; st.plug = 'hand';
      Pp.push(P('fe', FE_PLUG, {...seq(lf, [[0, 'idle', 'neutral'], [8, 'point', 'worried']]), gaze: [1.6, 0.6, -2.2], view: 'front'}));
      st.bk = {pop: 0, small: SM0, bottles: [0, 0, 0, 0], glow: 0}; st.baby = undefined;
      break; }
    case 'build': {
      const kd = W('build', 'dalawang'), ki = W('build', 'isinuksok'), km = W('build', 'malaki'), kp = W('build', 'pinalibutan'), kh = W('build', 'hot');
      const u = ease((lf - ki) / Math.max(10, km - ki)), sm: V3 = lerpV(SM0, SMN, u); sm[1] += 0.32 * Math.sin(Math.PI * u);
      st.bk = {pop: pop((lf - kd) / 10), small: sm, bottles: [0, 1, 2, 3].map((i) => pop((lf - kh + 4 - i * 7) / 7)), glow: 0};
      Pp.push(P('fe', FE, {...seq(lf, [[0, 'idle', 'proud'], [kd - 6, 'present', 'proud'], [ki - 4, 'reach', 'neutral'], [kp, 'think', 'neutral'], [kh, 'reach', 'happy']]), gaze: [BK[0], 0.6, BK[2]]}));
      Pp.push(P('nanay', NA, {act: 'idle', expr: 'worried', gaze: [BK[0], 0.6, BK[2]]}));
      st.baby = {p: [NA[0], 0.58, NA[2]], mode: 'held', mood: 'sleep', holder: 'nanay'}; Pp[1].act = 'cradle';
      break; }
    case 'doubt': {
      const a = W('doubt', 'doktor'), b = W('doubt', 'labada'), c = W('doubt', 'mamamatay');
      Pp.push(P('fe', FE, {act: 'proud', expr: 'neutral', gaze: [-1.5, 1, 0.5]}));
      Pp.push(P('nanay', NA, {act: 'idle', expr: 'worried'}));
      Pp.push(P('lolo', [-1.62, 0, 0.2], {...seq(lf, [[0, 'idle', 'smug'], [a, 'shrug', 'smug'], [b + 6, 'cross', 'smug']]), talk: talkIn(lf, a, b - 3), gaze: FE}));
      Pp.push(P('aling', [-1.02, 0, 0.62], {...seq(lf, [[0, 'idle', 'smirk'], [b - 2, 'laugh', 'grin'], [c, 'idle', 'smug']]), talk: talkIn(lf, b, c - 3), gaze: [BK[0], 0.6, BK[2]]}));
      Pp.push(P('mang', [-2.2, 0, 0.5], {...seq(lf, [[0, 'cross', 'angry'], [c - 2, 'point', 'angry']]), talk: talkIn(lf, c), gaze: [BK[0], 0.6, BK[2]]}));
      babyIn('sleep');
      break; }
    case 'cold': {
      Pp.push(P('fe', FE, {act: 'idle', expr: 'worried', gaze: [BK[0], 0.6, BK[2]]}), P('nanay', NA, {act: 'idle', expr: 'sad', gaze: [BK[0], 0.6, BK[2]]}));
      babyIn('cold'); st.lamp = 0.75;
      break; }
    case 'time': {
      const g = W('time', 'gabi'), l = W('time', 'linggo'), bu = W('time', 'buong');
      st.lamp = 0.75 - 0.5 * cl(lf / Math.max(1, g + 10)); st.dawn = ease((lf - g) / Math.max(10, l - g + 12));
      const flip = Math.floor((lf - bu) / 3); st.cal = DAYS[Math.max(0, Math.min(6, flip))]; void l;
      Pp.push(P('fe', FE, {act: 'tired', expr: 'tired', gaze: [BK[0], 0.6, BK[2]]}), P('nanay', NA, {act: 'slump', expr: 'tired', gaze: [BK[0], 0.6, BK[2]]}));
      babyIn('sleep');
      break; }
    case 'warm': {
      const l = W('warm', 'lumaban'), nb = W('warm', 'nabuhay');
      st.dawn = 1; st.lamp = 0; st.cal = 'LINGGO'; st.bk.glow = ease(lf / 20);
      Pp.push(P('fe', FE, {...seq(lf, [[0, 'idle', 'surprised'], [nb - 4, 'cheer', 'grin']]), gaze: [BK[0], 0.6, BK[2]]}));
      Pp.push(P('nanay', NA, {...seq(lf, [[0, 'idle', 'worried'], [l, 'idle', 'surprised'], [nb - 2, 'bounce', 'grin']]), gaze: [BK[0], 0.6, BK[2]]}));
      babyIn(lf >= l ? 'happy' : 'sleep');
      break; }
    case 'thermos': {
      const h = W('thermos', 'hangin'), wk = W('thermos', 'walang'), mk = W('thermos', 'makina');
      st.dawn = 1; st.lamp = 0; st.cal = 'LINGGO'; st.bk.glow = 0.6;
      st.diagram = pop((lf - h + 4) / 9) * (1 - cl((lf - wk + 6) / 6));
      st.machine = true; st.cover = ease((lf - mk + 4) / 8); st.plug = lf >= wk - 12 ? 'floor' : undefined;
      Pp.push(P('fe', FE, {...seq(lf, [[0, 'present', 'proud'], [h + 20, 'proud', 'smug']]), gaze: 'cam'}));
      Pp.push(P('nanay', [-1.55, 0, -0.45], {act: 'cradle', expr: 'happy'}));
      st.baby = {p: [-1.55, 0.58, -0.45], mode: 'held', mood: 'happy', holder: 'nanay'};
      break; }
    case 'laughed': {
      st.loc = 'barrio'; st.night = 0;
      Pp.push(P('lolo', [X0 - 0.75, 0, 1.6], {act: 'laugh', expr: 'grin'}), P('aling', [X0 - 0.05, 0, 2.05], {act: 'laugh', expr: 'grin', seed: 3}), P('mang', [X0 + 0.6, 0, 1.45], {act: 'laugh', expr: 'grin', seed: 7}));
      break; }
    case 'news': {
      st.loc = 'barrio'; st.night = 0; st.paper = {holder: 'paperboy'};
      const nt = W('news', 'national'), wk = ease(lf / 30), pb: V3 = [X0 + 2.6 - 1.25 * wk, 0, 2.4];
      Pp.push(P('lolo', [X0 - 0.75, 0, 1.6], {...seq(lf, [[0, 'idle', 'smirk'], [nt, 'idle', 'shock']]), gaze: pb}),
        P('aling', [X0 - 0.05, 0, 2.05], {...seq(lf, [[0, 'idle', 'smirk'], [nt + 4, 'idle', 'surprised']]), gaze: pb}),
        P('mang', [X0 + 0.6, 0, 1.45], {...seq(lf, [[0, 'idle', 'smirk'], [nt + 8, 'idle', 'shock']]), gaze: pb}));
      Pp.push(P('paperboy', pb, {act: lf < 30 ? 'walk' : 'present', expr: 'happy', gaze: 'cam', lf: lf - 30}));
      break; }
    case 'laundry': {
      st.loc = 'barrio'; st.night = 0; st.laundry = true;
      Pp.push(P('lolo', [X0 - 0.85, 0, 6.35], {act: 'reach', expr: 'tired', gaze: BATYA}), P('aling', [X0 + 0.85, 0, 6.45], {act: 'reach', expr: 'sad', gaze: BATYA}),
        P('mang', [X0 + 0.05, 0, 5.75], {act: 'tired', expr: 'tired', gaze: BATYA}));
      break; }
  }
  autoGaze(Pp, []);
  return st;
}
