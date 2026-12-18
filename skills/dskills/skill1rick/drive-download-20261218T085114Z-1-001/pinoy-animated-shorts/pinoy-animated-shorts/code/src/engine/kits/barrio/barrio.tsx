// ENGINE kit "barrio": a 1940s Philippine village for the flat-character / 3D-toon look.
//   Interior: nipa hut room (bamboo walls + floor, nipa roof, capiz window, door), papag bench, dulang table, banig mat,
//             gasera oil lamp, wall calendar, city incubator (+ cord / plug, cloth cover), thermos, thermos diagram card.
//   Hero:     two nested bamboo laundry baskets with hot-water bottles (the brightest, most detailed object) + baby bundle.
//   Exterior: stilt huts, coconut palms, bamboo fence, road sign, dirt yard, river bank, batya tub, clothesline, sky (night/day).
// All sizes in metres for the short-legged cast (adult head top ~1.35 m).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon} from '../../look/look';
import * as P from './paint';
export type V3 = [number, number, number];

// ---------- materials (built once) ----------
const MC = new Map<string, THREE.Material>();
const mat = (k: string, f: () => THREE.Material) => { let m = MC.get(k); if (!m) { m = f(); MC.set(k, m); } return m; };
const toon = (k: string, o: THREE.MeshToonMaterialParameters) => mat(k, () => lookToon({side: THREE.DoubleSide, ...o}));
const basic = (k: string, o: THREE.MeshBasicMaterialParameters) => mat(k, () => new THREE.MeshBasicMaterial({side: THREE.DoubleSide, ...o}));
const texRep = (t: THREE.Texture, x: number, y: number) => { const c = t.clone(); c.wrapS = c.wrapT = THREE.RepeatWrapping; c.repeat.set(x, y); c.needsUpdate = true; return c; };
const tm = (k: string, t: () => THREE.Texture, x: number, y: number, color = '#ffffff') => toon(`${k}:${x}:${y}:${color}`, {map: texRep(t(), x, y), color});
const C = {ink: '#241726', wood: '#7a4a28', woodL: '#9a6a3a', bamboo: '#c9a45e', tin: '#8f969e', red: '#c8432a', cream: '#f4ead6'};
const col = (c: string) => toon('c' + c, {color: c});

// ---------- geometry helpers ----------
const G = {box: new THREE.BoxGeometry(1, 1, 1), cyl: new THREE.CylinderGeometry(0.5, 0.5, 1, 14), plane: new THREE.PlaneGeometry(1, 1), sph: new THREE.SphereGeometry(0.5, 16, 12), circ: new THREE.CircleGeometry(0.5, 32)};
const Box: React.FC<{p: V3; s: V3; m: THREE.Material; r?: V3; shadow?: boolean}> = ({p, s, m, r, shadow}) => <mesh geometry={G.box} material={m} position={p} scale={s} rotation={r ?? [0, 0, 0]} castShadow={shadow} receiveShadow />;
const Cyl: React.FC<{p: V3; r: number; h: number; m: THREE.Material; rot?: V3}> = ({p, r, h, m, rot}) => <mesh geometry={G.cyl} material={m} position={p} scale={[r * 2, h, r * 2]} rotation={rot ?? [0, 0, 0]} castShadow receiveShadow />;
/** a pole between two points */
const Pole: React.FC<{a: V3; b: V3; r: number; m: THREE.Material}> = ({a, b, r, m}) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), L = d.length(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return <mesh geometry={G.cyl} material={m} position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q} scale={[r * 2, L, r * 2]} castShadow />;
};
const yawTo = (p: V3, cam: THREE.Vector3) => Math.atan2(cam.x - p[0], cam.z - p[2]);
/** camera-facing card */
export const Card: React.FC<{p: V3; w: number; h: number; t: THREE.Texture; cam: THREE.Vector3; k?: number; tilt?: number; lit?: boolean; op?: number}> = ({p, w, h, t, cam, k = 1, tilt = 0, lit, op = 1}) => {
  const m = lit ? toon('cardL' + t.uuid, {map: t, alphaTest: 0.5}) : basic('card' + t.uuid + op, {map: t, alphaTest: op < 1 ? 0 : 0.5, transparent: op < 1, opacity: op, toneMapped: false});
  if (k <= 0.001) return null;
  return <group position={p} rotation={[0, yawTo(p, cam), 0]}><mesh geometry={G.plane} material={m} scale={[w * k, h * k, 1]} rotation={[tilt, 0, 0]} /></group>;
};
const Glow: React.FC<{p: V3; s: number; col?: string; op?: number}> = ({p, s, col: c = '255,190,110', op = 1}) => {
  if (op <= 0.01) return null;
  const o = Math.round(op * 20) / 20, m = mat('glowS' + c + o, () => new THREE.SpriteMaterial({map: P.glow(c), transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false})) as THREE.SpriteMaterial;
  return <sprite material={m} position={p} scale={[s, s, 1]} />;
};

// =====================================================================================================================
// INTERIOR: nipa hut room at the origin. x -2.6..2.6, z -2.2..2.2 (front open toward +z), walls 2.1 m, ridge 3.2 m.
// =====================================================================================================================
export const ROOM = {x0: -2.6, x1: 2.6, z0: -2.2, z1: 2.2, h: 2.1, ridge: 3.2, win: {x0: -0.7, x1: 0.3, y0: 0.85, y1: 1.6}, door: {z0: -0.1, z1: 0.9, y1: 1.75}};
const WT = 0.08;
const Wall: React.FC<{x0: number; x1: number; y0: number; y1: number; at: number; axis: 'x' | 'z'}> = ({x0, x1, y0, y1, at, axis}) => {
  const w = x1 - x0, h = y1 - y0, m = tm('bw', P.bambooWall, Math.max(0.3, w), Math.max(0.3, h / 2.1) * 2.1 / 2.1, '#ffffff');
  return axis === 'z' ? <Box p={[(x0 + x1) / 2, (y0 + y1) / 2, at]} s={[w, h, WT]} m={m} /> : <Box p={[at, (y0 + y1) / 2, (x0 + x1) / 2]} s={[WT, h, w]} m={m} />;
};
export const HutInterior: React.FC<{win: string; door: string; moon?: number; night?: number; cam?: THREE.Vector3}> = ({win, door, moon = 1, night = 1, cam}) => {
  const R = ROOM, w = R.win, d = R.door, wood = col(C.wood), woodL = col(C.woodL);
  const slope = Math.hypot(R.z1 + 0.25, R.ridge - R.h), ang = Math.atan2(R.ridge - R.h, R.z1 + 0.25);
  return (<group>
    {cam && <Sky night={night} at={[cam.x, 0, cam.z]} />}
    <mesh geometry={G.plane} material={tm('dirtU', () => P.dirt('#7a6448'), 20, 20)} rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.0, 0]} scale={[80, 80, 1]} />
    {[-2.4, -1.2, 0, 1.2, 2.4].map((x) => <Cyl key={x} p={[x, -0.5, R.z1 - 0.05]} r={0.07} h={1.0} m={wood} />)}
    {/* floor (raised bamboo slats) + under-floor dark edge */}
    <mesh geometry={G.plane} material={tm('bf', P.bambooFloor, 5, 4)} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} scale={[R.x1 - R.x0, R.z1 - R.z0, 1]} receiveShadow />
    <Box p={[0, -0.06, R.z1 + 0.04]} s={[R.x1 - R.x0 + 0.1, 0.12, 0.1]} m={wood} />
    {/* back wall around the window */}
    <Wall axis="z" at={R.z0} x0={R.x0} x1={w.x0} y0={0} y1={R.h} /><Wall axis="z" at={R.z0} x0={w.x1} x1={R.x1} y0={0} y1={R.h} />
    <Wall axis="z" at={R.z0} x0={w.x0} x1={w.x1} y0={0} y1={w.y0} /><Wall axis="z" at={R.z0} x0={w.x0} x1={w.x1} y0={w.y1} y1={R.h} />
    {/* window frame + open capiz shutters + what is outside */}
    {[[w.x0, w.y0, w.x1, w.y0], [w.x0, w.y1, w.x1, w.y1]].map((q, i) => <Box key={'h' + i} p={[(q[0] + q[2]) / 2, q[1], R.z0 + 0.03]} s={[q[2] - q[0] + 0.1, 0.07, 0.12]} m={wood} />)}
    {[w.x0, w.x1].map((x, i) => <Box key={'v' + i} p={[x, (w.y0 + w.y1) / 2, R.z0 + 0.03]} s={[0.07, w.y1 - w.y0 + 0.1, 0.12]} m={wood} />)}
    {[-1, 1].map((s) => { const hx = s < 0 ? w.x0 : w.x1, sw = (w.x1 - w.x0) / 2;
      return <group key={s} position={[hx, (w.y0 + w.y1) / 2, R.z0 + 0.06]} rotation={[0, s * -1.15, 0]}><mesh geometry={G.plane} material={toon('capiz', {map: P.capiz()})} position={[s * sw / 2, 0, 0]} scale={[sw, w.y1 - w.y0, 1]} /></group>; })}
    <mesh geometry={G.plane} material={basic('winsky' + win, {color: win, toneMapped: false})} position={[(w.x0 + w.x1) / 2, (w.y0 + w.y1) / 2, R.z0 - 0.6]} scale={[3, 2.2, 1]} />
    {moon > 0.01 && <mesh geometry={G.circ} material={basic('moonW' + Math.round(moon * 10), {color: '#fff4d6', toneMapped: false, transparent: true, opacity: Math.round(moon * 10) / 10})} position={[w.x0 + 0.35, w.y1 - 0.12, R.z0 - 0.55]} scale={[0.16, 0.16, 1]} />}
    {/* left wall with the door */}
    <Wall axis="x" at={R.x0} x0={R.z0} x1={d.z0} y0={0} y1={R.h} /><Wall axis="x" at={R.x0} x0={d.z1} x1={R.z1} y0={0} y1={R.h} />
    <Wall axis="x" at={R.x0} x0={d.z0} x1={d.z1} y0={d.y1} y1={R.h} />
    {[d.z0, d.z1].map((z, i) => <Box key={i} p={[R.x0 + 0.02, d.y1 / 2, z]} s={[0.12, d.y1, 0.08]} m={wood} />)}
    <mesh geometry={G.plane} material={basic('door' + door, {color: door, toneMapped: false})} position={[R.x0 - 0.7, 1, (d.z0 + d.z1) / 2]} rotation={[0, Math.PI / 2, 0]} scale={[3, 2.6, 1]} />
    {/* right wall */}
    <Wall axis="x" at={R.x1} x0={R.z0} x1={R.z1} y0={0} y1={R.h} />
    {/* posts + top beams */}
    {[[R.x0, R.z0], [R.x1, R.z0], [R.x0, R.z1], [R.x1, R.z1], [0, R.z0]].map((q, i) => <Cyl key={i} p={[q[0], R.h / 2, q[1]]} r={0.07} h={R.h + 0.1} m={woodL} />)}
    <Box p={[0, R.h, R.z0]} s={[R.x1 - R.x0 + 0.2, 0.1, 0.14]} m={wood} />
    {[R.x0, R.x1].map((x, i) => <Box key={i} p={[x, R.h, 0]} s={[0.14, 0.1, R.z1 - R.z0 + 0.2]} m={wood} />)}
    {/* nipa roof: two slopes, ridge along x */}
    {[-1, 1].map((s) => <mesh key={s} geometry={G.plane} material={tm('nipa', P.nipa, 6, 3)} position={[0, (R.h + R.ridge) / 2, s * (R.z1 + 0.25) / 2]} rotation={[s * (Math.PI / 2 - ang) * -1 + (s > 0 ? 0 : 0), 0, 0]} scale={[R.x1 - R.x0 + 0.6, slope, 1]} />)}
    {[-2, -1, 0, 1, 2].map((i) => [-1, 1].map((s) => <Pole key={i + ':' + s} a={[i * 1.25, R.h + 0.04, s * (R.z1 + 0.05)]} b={[i * 1.25, R.ridge - 0.05, 0]} r={0.035} m={woodL} />))}
    <Cyl p={[0, R.ridge - 0.06, 0]} r={0.06} h={R.x1 - R.x0 + 0.4} m={woodL} rot={[0, 0, Math.PI / 2]} />
  </group>);
};
/** papag: low bamboo bench (top at 0.35) */
export const Papag: React.FC<{p: V3; w?: number; d?: number}> = ({p, w = 1.0, d = 0.6}) => {
  const top = 0.35, wood = col(C.woodL);
  return (<group position={p}>
    {Array.from({length: 7}, (_, i) => <Cyl key={i} p={[0, top - 0.02, -d / 2 + (i + 0.5) * d / 7]} r={d / 14 * 0.92} h={w} m={col('#c9a45e')} rot={[0, 0, Math.PI / 2]} />)}
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sz], i) => <Cyl key={i} p={[sx * (w / 2 - 0.06), top / 2 - 0.02, sz * (d / 2 - 0.06)]} r={0.035} h={top - 0.02} m={wood} />)}
    {[-1, 1].map((s) => <Box key={s} p={[0, top - 0.07, s * (d / 2 - 0.05)]} s={[w, 0.05, 0.05]} m={col(C.wood)} />)}
  </group>);
};
/** dulang: low wooden table (top at 0.4) */
export const Dulang: React.FC<{p: V3; w?: number; d?: number}> = ({p, w = 0.9, d = 0.5}) => (<group position={p}>
  <Box p={[0, 0.38, 0]} s={[w, 0.05, d]} m={tm('dwood', () => P.weave('#9a6a3a', '#7a4a28'), 2, 1)} />
  {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sz], i) => <Box key={i} p={[sx * (w / 2 - 0.06), 0.18, sz * (d / 2 - 0.06)]} s={[0.05, 0.36, 0.05]} m={col(C.wood)} />)}
</group>);
export const Banig: React.FC<{p: V3; w: number; d: number; ry?: number}> = ({p, w, d, ry = 0}) =>
  <mesh geometry={G.plane} material={toon('banig', {map: P.banig()})} position={[p[0], 0.006, p[2]]} rotation={[-Math.PI / 2, 0, ry]} scale={[w, d, 1]} receiveShadow />;

// ---------- the hero: bamboo laundry basket(s) ----------
const basketGeo = new THREE.CylinderGeometry(0.5, 0.41, 1, 28, 1, true);
/** one bamboo laundry basket: base centre p (bottom), radius r, height h */
export const Basket: React.FC<{p: V3; r: number; h: number; tone?: string; laundry?: boolean}> = ({p, r, h, tone = '#d2ad66', laundry}) => {
  const m = toon('bk' + tone, {map: texRep(P.weave(tone, '#a47a3c'), 7, 1.6)});
  return (<group position={p}>
    <mesh geometry={basketGeo} material={m} position={[0, h / 2, 0]} scale={[r * 2, h, r * 2]} castShadow receiveShadow />
    <mesh geometry={G.circ} material={m} position={[0, 0.006, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[r * 1.64, r * 1.64, 1]} />
    <mesh position={[0, h, 0]} rotation={[Math.PI / 2, 0, 0]} material={col('#8a5a2c')} castShadow><torusGeometry args={[r, Math.max(0.012, r * 0.07), 8, 32]} /></mesh>
    <mesh position={[0, 0.02, 0]} rotation={[Math.PI / 2, 0, 0]} material={col('#5a3618')}><torusGeometry args={[r * 0.82, Math.max(0.01, r * 0.05), 8, 32]} /></mesh>
    {laundry && <group position={[0, h * 0.9, 0]}>{[['#f4ead6', -0.3, 0.1, 0.3], ['#5b7fb5', 0.28, -0.15, 1.2], ['#d0532f', 0.0, 0.32, 2.0], ['#e2c27a', -0.12, -0.32, 0.7], ['#e8e0f0', 0.3, 0.25, 2.6], ['#3f9a8c', 0.02, 0.0, 1.6]].map(([c, x, z, ry], i) =>
      <mesh key={i} geometry={G.box} material={col(c as string)} position={[(x as number) * r, 0.03 + (i % 3) * 0.022, (z as number) * r]} rotation={[0.08 * (i % 2), ry as number, 0.06]} scale={[r * 0.95, 0.035, r * 0.6]} />)}</group>}
  </group>);
};
/** red rubber hot-water bottle standing in the gap (k = pop scale 0..1) */
const Bottle: React.FC<{p: V3; ry: number; k: number}> = ({p, ry, k}) => k <= 0.01 ? null : (
  <group position={p} rotation={[0.12, ry, 0]} scale={[k, k, k]}>
    <mesh geometry={G.sph} material={col('#d23a2a')} position={[0, 0.09, 0]} scale={[0.15, 0.19, 0.05]} castShadow />
    <Cyl p={[0, 0.2, 0]} r={0.022} h={0.05} m={col('#a82a1e')} />
    <Cyl p={[0, 0.232, 0]} r={0.028} h={0.02} m={col('#f2b234')} />
  </group>);
/** the two nested baskets + bottles + warm glow. small: base position of the small basket (nests when it reaches big + [0,0.05,0]) */
export const NestedBaskets: React.FC<{big: V3; small: V3; bottles: number[]; glow?: number}> = ({big, small, bottles, glow = 0}) => (<group>
  <Basket p={big} r={0.3} h={0.3} />
  <Basket p={small} r={0.22} h={0.25} tone="#dcb872" />
  {bottles.map((k, i) => { const a = Math.PI * 0.25 + i * Math.PI / 2; return <Bottle key={i} k={k} ry={-a + Math.PI / 2} p={[big[0] + Math.cos(a) * 0.228, big[1] + 0.1, big[2] + Math.sin(a) * 0.228]} />; })}
  <Glow p={[big[0], big[1] + 0.3, big[2]]} s={0.9} op={glow * 0.4} />
</group>);
export const Baby: React.FC<{p: V3; mode: 'held' | 'lying'; mood: 'sleep' | 'cold' | 'happy'; cam: THREE.Vector3; f: number}> = ({p, mode, mood, cam, f}) => {
  const sh = mood === 'cold' ? 0.006 * Math.sin(f * 2.1) : 0, w = 0.4, h = w * 300 / 512;
  const m = basic('baby' + mood, {map: P.babyTex(mood), alphaTest: 0.5, toneMapped: false});
  const yaw = yawTo(p, cam), tiltX = mode === 'lying' ? -Math.min(1.1, Math.max(0.35, Math.atan2(cam.y - p[1], Math.hypot(cam.x - p[0], cam.z - p[2])) * 0.75)) : 0;
  return <group position={[p[0] + sh, p[1], p[2]]} rotation={[0, yaw, 0]}><mesh geometry={G.plane} material={m} scale={[w, h, 1]} rotation={[tiltX, 0, 0]} /></group>;
};

// ---------- small props ----------
/** gasera: tin oil lamp with a flickering flame. k = flame size 0..1 (burns down over the night) */
export const Gasera: React.FC<{p: V3; k: number; f: number; cam: THREE.Vector3}> = ({p, k, f, cam}) => {
  const fl = 1 + 0.08 * Math.sin(f * 0.9) + 0.05 * Math.sin(f * 2.3 + 1), tin = col(C.tin);
  return (<group position={p}>
    <Cyl p={[0, 0.06, 0]} r={0.055} h={0.12} m={tin} /><Cyl p={[0, 0.135, 0]} r={0.022} h={0.04} m={col('#6b7078')} />
    <mesh geometry={G.box} material={col('#f2b234')} position={[0, 0.075, 0.056]} scale={[0.06, 0.035, 0.002]} />
    {k > 0.02 && <Card p={[0, 0.2 + 0.05 * k * fl, 0]} w={0.06} h={0.12} k={k * fl} t={P.flame()} cam={cam} />}
    <Glow p={[0, 0.21, 0]} s={0.9 * k * fl} op={Math.min(1, k * 1.2)} />
  </group>);
};
/** wall calendar */
export const Calendar: React.FC<{p: V3; day: string}> = ({p, day}) => <mesh geometry={G.plane} material={toon('cal' + day, {map: P.calTex(day)})} position={p} scale={[0.32, 0.4, 1]} />;
const clothSkirt = new THREE.CylinderGeometry(0.62, 0.74, 1, 4, 1, true);
/** city incubator: metal cabinet on legs, glass hood. cover 0..1 = cloth thrown over it */
export const Incubator: React.FC<{p: V3; cover?: number}> = ({p, cover = 0}) => {
  const metal = col('#b8c2cc'), dark = col('#5a6470');
  return (<group position={p}>
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sz], i) => <Cyl key={i} p={[sx * 0.3, 0.25, sz * 0.18]} r={0.022} h={0.5} m={dark} />)}
    <Box p={[0, 0.66, 0]} s={[0.72, 0.32, 0.46]} m={metal} shadow />
    <Box p={[0, 0.66, 0.232]} s={[0.5, 0.18, 0.01]} m={col('#9aa6b2')} />
    <mesh geometry={G.circ} material={col('#f4ead6')} position={[0.24, 0.66, 0.24]} scale={[0.08, 0.08, 1]} />
    <mesh position={[0, 0.94, 0]} material={mat('glass', () => lookToon({color: '#bfe3f2', transparent: true, opacity: 0.45}))} scale={[0.66, 0.24, 0.4]}><boxGeometry /></mesh>
    {cover > 0.01 && <group position={[0, 1.2, 0]} scale={[1, cover, 1]}><group position={[0, -1.2, 0]}>
      {/* draped cloth dropped over it from the top: a square skirt that flares at the hem, rounded top, fold texture */}
      <mesh geometry={clothSkirt} material={toon('clothS', {map: P.cloth()})} position={[0, 0.6, 0]} rotation={[0, Math.PI / 4, 0]} scale={[0.97, 1.2, 0.68]} castShadow />
      <mesh geometry={G.sph} material={toon('clothT', {color: '#ece0c4'})} position={[0, 1.2, 0]} scale={[0.86, 0.18, 0.6]} />
    </group></group>}
  </group>);
};
/** sagging electric cord a -> b with a plug at b */
export const Cord: React.FC<{a: V3; b: V3; sag?: number}> = ({a, b, sag = 0.25}) => {
  const key = [...a, ...b].map((v) => v.toFixed(3)).join(',');
  const geo = useMemo(() => { const m = new THREE.Vector3((a[0] + b[0]) / 2, Math.min(a[1], b[1]) - sag, (a[2] + b[2]) / 2);
    const cur = new THREE.CatmullRomCurve3([new THREE.Vector3(...a), m, new THREE.Vector3(...b)]); return new THREE.TubeGeometry(cur, 24, 0.009, 6, false); }, [key]);
  return (<group>
    <mesh geometry={geo} material={col('#2a2630')} />
    <group position={b} scale={[1.6, 1.6, 1.6]}><Box p={[0, 0, 0]} s={[0.05, 0.07, 0.035]} m={col('#2a2630')} />{[-1, 1].map((s) => <Box key={s} p={[s * 0.012, 0.05, 0]} s={[0.006, 0.035, 0.006]} m={col('#d8b040')} />)}</group>
  </group>);
};
export const Thermos: React.FC<{p: V3}> = ({p}) => (<group position={p}>
  <Cyl p={[0, 0.14, 0]} r={0.06} h={0.28} m={col('#c8432a')} /><Cyl p={[0, 0.16, 0]} r={0.062} h={0.06} m={col('#f4ead6')} />
  <Cyl p={[0, 0.31, 0]} r={0.05} h={0.07} m={col('#8f969e')} /><Cyl p={[0.0, 0.355, 0]} r={0.03} h={0.025} m={col('#3a3a46')} />
</group>);

// =====================================================================================================================
// EXTERIOR: barrio around X0 (yard / path / river). Night or day decided by the story light; huts glow at night.
// =====================================================================================================================
export const Sky: React.FC<{night: number; at: V3}> = ({night, at}) => {
  const t = night > 0.5 ? P.skyTex('#0a0f2e', '#1b2a5c', '#3a4a78', 1400) : P.skyTex('#3f7fd0', '#8fc0ec', '#f2e6c8', 0);
  return <mesh position={at} scale={[150, 150, 150]} material={basic('sky' + t.uuid, {map: t, side: THREE.BackSide, toneMapped: false, fog: false})}><sphereGeometry args={[1, 32, 16]} /></mesh>;
};
export const Moon: React.FC<{p: V3; cam: THREE.Vector3}> = ({p, cam}) => (<group>
  <Card p={p} w={3.2} h={3.2} t={P.glow('255,244,214')} cam={cam} op={0.55} />
  <group position={p} rotation={[0, yawTo(p, cam), 0]}><mesh geometry={G.circ} material={basic('moon', {color: '#fff4d6', toneMapped: false})} scale={[1.2, 1.2, 1]} /></group>
</group>);
export const Ground: React.FC<{at: V3; size?: number}> = ({at, size = 120}) => (<group>
  <mesh geometry={G.plane} material={tm('dirt', () => P.dirt(), size / 4, size / 4)} rotation={[-Math.PI / 2, 0, 0]} position={[at[0], 0, at[2]]} scale={[size, size, 1]} receiveShadow />
</group>);
/** grass patch (flat) */
export const Grass: React.FC<{p: V3; w: number; d: number}> = ({p, w, d}) => <mesh geometry={G.plane} material={tm('grass', P.grass, w / 2, d / 2)} rotation={[-Math.PI / 2, 0, 0]} position={[p[0], 0.004, p[2]]} scale={[w, d, 1]} receiveShadow />;
/** bahay kubo on stilts: platform 0.9 m, room 2.4 x 2.0, pyramid nipa roof, front window + ladder. lit = warm window at night */
export const StiltHut: React.FC<{p: V3; ry?: number; lit?: number}> = ({p, ry = 0, lit = 0}) => {
  const wood = col(C.wood), base = 0.9, W = 2.4, D = 2.0, H = 1.6;
  return (<group position={p} rotation={[0, ry, 0]}>
    {[-1, 0, 1].map((i) => [-1, 1].map((s) => <Cyl key={i + ':' + s} p={[i * (W / 2 - 0.1), base / 2, s * (D / 2 - 0.1)]} r={0.06} h={base} m={wood} />))}
    <Box p={[0, base, 0]} s={[W + 0.3, 0.1, D + 0.3]} m={tm('bfx', P.bambooFloor, 2, 2)} />
    <Box p={[0, base + H / 2, 0]} s={[W, H, D]} m={tm('bwx', P.bambooWall, 2.4, 1.6)} shadow />
    <mesh position={[0, base + H + 0.75, 0]} rotation={[0, Math.PI / 4, 0]} material={tm('nipax', P.nipa, 4, 2)} castShadow><coneGeometry args={[2.25, 1.5, 4, 1]} /></mesh>
    <mesh geometry={G.plane} material={basic('hutwin' + lit.toFixed(2), {color: new THREE.Color('#2a1c18').lerp(new THREE.Color('#ffb85a'), lit), toneMapped: false})} position={[0.5, base + H * 0.55, D / 2 + 0.011]} scale={[0.6, 0.5, 1]} />
    <mesh geometry={G.plane} material={col('#3a2418')} position={[-0.55, base + 0.62, D / 2 + 0.011]} scale={[0.55, 1.1, 1]} />
    {lit > 0.05 && <Glow p={[0.5, base + H * 0.55, D / 2 + 0.2]} s={1.6} op={lit * 0.7} />}
    {/* ladder */}
    <Pole a={[-0.8, 0, D / 2 + 0.7]} b={[-0.8, base, D / 2 + 0.12]} r={0.03} m={wood} /><Pole a={[-0.3, 0, D / 2 + 0.7]} b={[-0.3, base, D / 2 + 0.12]} r={0.03} m={wood} />
    {[0.2, 0.45, 0.7].map((y) => <Pole key={y} a={[-0.8, y, D / 2 + 0.7 - y * 0.64]} b={[-0.3, y, D / 2 + 0.7 - y * 0.64]} r={0.022} m={wood} />)}
  </group>);
};
/** coconut palm: curved trunk of segments + drooping fronds */
export const Palm: React.FC<{p: V3; h?: number; lean?: number; ry?: number}> = ({p, h = 5, lean = 0.35, ry = 0}) => {
  const N = 8, pts: V3[] = Array.from({length: N + 1}, (_, i) => { const u = i / N; return [lean * h * u * u, h * u, 0]; });
  const trunk = col('#8a6a48'), fm = basic('frond', {map: P.frond(), alphaTest: 0.5, toneMapped: true}), top = pts[N];
  return (<group position={p} rotation={[0, ry, 0]}>
    {pts.slice(1).map((q, i) => <Pole key={i} a={pts[i]} b={q} r={0.13 - i * 0.008} m={trunk} />)}
    {Array.from({length: 9}, (_, i) => { const a = (i / 9) * Math.PI * 2;
      return <group key={i} position={top} rotation={[0, a, 0]}><mesh geometry={G.plane} material={fm} position={[1.0, -0.25, 0]} rotation={[-Math.PI / 2 + 0.2 * (i % 2), 0, -0.45]} scale={[2.2, 0.55, 1]} /></group>; })}
    {[0, 2.1, 4.2].map((a, i) => <mesh key={i} geometry={G.sph} material={col('#5a7a2a')} position={[top[0] + Math.cos(a) * 0.14, top[1] - 0.15, top[2] + Math.sin(a) * 0.14]} scale={[0.18, 0.2, 0.18]} />)}
  </group>);
};
export const Fence: React.FC<{a: V3; b: V3; n?: number}> = ({a, b, n = 12}) => {
  const m = col('#c9a45e'), pts = Array.from({length: n}, (_, i) => [a[0] + (b[0] - a[0]) * i / (n - 1), 0, a[2] + (b[2] - a[2]) * i / (n - 1)] as V3);
  return (<group>{pts.map((q, i) => <Cyl key={i} p={[q[0], 0.45 + (i % 2) * 0.05, q[2]]} r={0.035} h={0.9 + (i % 2) * 0.1} m={m} />)}
    {[0.35, 0.7].map((y) => <Pole key={y} a={[a[0], y, a[2]]} b={[b[0], y, b[2]]} r={0.025} m={m} />)}</group>);
};
/** road sign on a post, facing +z rotated by ry */
export const RoadSign: React.FC<{p: V3; ry?: number; a: string; b: string}> = ({p, ry = 0, a, b}) => (<group position={p} rotation={[0, ry, 0]}>
  <Cyl p={[0, 0.8, 0]} r={0.05} h={1.6} m={col(C.wood)} />
  <mesh geometry={G.plane} material={toon('sign' + a + b, {map: P.signTex(a, b), alphaTest: 0.5})} position={[0.35, 1.35, 0.06]} scale={[1.2, 0.47, 1]} />
</group>);
export const River: React.FC<{x0: number; x1: number; z0: number; z1: number}> = ({x0, x1, z0, z1}) => (<group>
  <mesh geometry={G.plane} material={tm('water', P.water, (x1 - x0) / 3, (z1 - z0) / 3)} rotation={[-Math.PI / 2, 0, 0]} position={[(x0 + x1) / 2, 0.012, (z0 + z1) / 2]} scale={[x1 - x0, z1 - z0, 1]} />
  <mesh geometry={G.plane} material={col('#8a7a5a')} rotation={[-Math.PI / 2, 0, 0]} position={[(x0 + x1) / 2, 0.008, z0 - 0.3]} scale={[x1 - x0, 0.8, 1]} />
  {Array.from({length: 9}, (_, i) => <mesh key={i} geometry={G.sph} material={col(i % 2 ? '#8a8478' : '#a09a8c')} position={[x0 + 1 + i * (x1 - x0 - 2) / 8, 0.05, z0 - 0.1 + (i % 3) * 0.12]} scale={[0.5, 0.18, 0.35]} />)}
</group>);
/** batya: wooden wash tub (+ soapy water) */
export const Batya: React.FC<{p: V3}> = ({p}) => (<group position={p}>
  <mesh geometry={new THREE.CylinderGeometry(0.5, 0.42, 1, 24, 1, true)} material={tm('batya', () => P.weave('#9a6a3a', '#6b4a2a'), 6, 1)} position={[0, 0.14, 0]} scale={[0.9, 0.28, 0.9]} castShadow />
  <mesh geometry={G.circ} material={col('#dbe8ec')} position={[0, 0.22, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.8, 0.8, 1]} />
  {[[0.1, 0.12], [-0.15, -0.05], [0.05, -0.2], [-0.05, 0.18]].map(([x, z], i) => <mesh key={i} geometry={G.sph} material={col('#ffffff')} position={[x, 0.24, z]} scale={[0.1, 0.06, 0.1]} />)}
  <mesh position={[0, 0.28, 0]} rotation={[Math.PI / 2, 0, 0]} material={col('#5a3618')}><torusGeometry args={[0.45, 0.025, 8, 28]} /></mesh>
</group>);
export const Clothesline: React.FC<{a: V3; b: V3; f: number}> = ({a, b, f}) => {
  const cols = ['#f4ead6', '#5b7fb5', '#d0532f', '#f2b234', '#3f9a8c', '#e8e0f0'], n = cols.length;
  return (<group>
    <Pole a={[a[0], 0, a[2]]} b={a} r={0.04} m={col(C.wood)} /><Pole a={[b[0], 0, b[2]]} b={b} r={0.04} m={col(C.wood)} />
    <Pole a={a} b={b} r={0.008} m={col('#3a3a46')} />
    {cols.map((c, i) => { const u = (i + 0.7) / (n + 0.4), x = a[0] + (b[0] - a[0]) * u, z = a[2] + (b[2] - a[2]) * u, y = a[1] - 0.06 - 0.12 * Math.sin(Math.PI * u);
      return <mesh key={i} geometry={G.plane} material={col(c)} position={[x, y - 0.22, z]} rotation={[0.08 * Math.sin(f * 0.07 + i), Math.atan2(-(b[2] - a[2]), b[0] - a[0]), 0]} scale={[0.36, 0.42, 1]} castShadow />; })}
  </group>);
};
