// "Basket ng Labahan" set: nipa hut interior or barrio exterior (engine/kits/barrio) + the story props driven by the stage.
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {HutInterior, Papag, Dulang, Banig, NestedBaskets, Baby, Gasera, Calendar, Incubator, Cord, Thermos, Card,
  Sky, Moon, Ground, Grass, StiltHut, Palm, Fence, RoadSign, River, Batya, Basket, Clothesline, type V3} from '../../engine/kits/barrio/barrio';
import * as PT from '../../engine/kits/barrio/paint';
import {charPts} from '../../engine/camera/camera';
import {LOOKS} from '../../engine/chars/charparts';
import {X0, BK, PAPAG, DULANG, GASERA, THERMOS, CAL, MACHINE, DIAG, FLOORPLUG, BATYA, type Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};   // set to '02_fe_del_mundo/voice.wav' / '02_fe_del_mundo/sfx.wav' after you make them (references/09)
export const useSetData = () => null;
type P = {d: unknown; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

const mix = (a: string, b: string, t: number) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), Math.max(0, Math.min(1, t))).getHexString();
/** chest point of a holder, pulled a little toward the camera (the bundle is in front of the body) */
const chest = (st: Stage, who: string, cam: THREE.Vector3, y = 0.6): V3 | null => {
  const q = st.people.find((p) => p.who === who); if (!q) return null; const S = LOOKS[q.who].scale ?? 1;
  const d = new THREE.Vector3(cam.x - q.p[0], 0, cam.z - q.p[2]).normalize().multiplyScalar(0.14);
  return [q.p[0] + d.x, y * S, q.p[2] + d.z];
};

const Hut: React.FC<P> = ({f, st, cam, vel}) => {
  const win = mix('#1b2550', '#f6c890', st.dawn), door = mix('#141a38', '#e8d8b0', st.dawn);
  let plugAt: V3 | null = null;
  if (st.plug === 'hand') { const i = st.people.findIndex((p) => p.who === 'fe'); if (i >= 0) { const q = charPts(st.people[i], f, cam, vel[i]).handR; plugAt = [q.x, q.y, q.z]; } }
  if (st.plug === 'floor') plugAt = FLOORPLUG;
  const bkPop = st.bk.pop;
  let baby: V3 | null = null;
  if (st.baby) baby = st.baby.holder ? chest(st, st.baby.holder, cam) : st.baby.p;
  return (<group>
    <HutInterior win={win} door={door} moon={1 - st.dawn} night={st.dawn < 0.5 ? 1 : 0} cam={cam} />
    <Banig p={[0.4, 0, -0.35]} w={1.9} d={1.2} />
    <Papag p={PAPAG} w={1.3} d={0.62} />
    <Dulang p={DULANG} />
    <Gasera p={GASERA} k={st.lamp} f={f} cam={cam} />
    <Thermos p={THERMOS} />
    <Calendar p={CAL} day={st.cal} />
    {bkPop > 0.01 && <group position={BK} scale={[bkPop, bkPop, bkPop]}><group position={[-BK[0], -BK[1], -BK[2]]}>
      <NestedBaskets big={BK} small={st.bk.small} bottles={st.bk.bottles} glow={st.bk.glow} /></group></group>}
    {st.machine && <Incubator p={MACHINE} cover={st.cover} />}
    {st.machine && plugAt && st.cover < 0.5 && <Cord a={[MACHINE[0] - 0.36, 0.62, MACHINE[2] - 0.12]} b={plugAt} sag={st.plug === 'floor' ? 0.02 : 0.3} />}
    {st.diagram > 0.01 && <Card p={DIAG} w={0.62} h={0.68} t={PT.diagramTex()} cam={cam} k={st.diagram} />}
    {st.baby && baby && <Baby p={baby} mode={st.baby.mode} mood={st.baby.mood} cam={cam} f={f} />}
  </group>);
};

const HUTS: [V3, number, number][] = [[[X0 - 4.5, 0, -5.5], 0.3, 0.9], [[X0 + 3.8, 0, -7.0], -0.2, 0.6], [[X0 + 8.5, 0, -2.5], -0.7, 0.8], [[X0 - 9, 0, -1.5], 0.6, 0.5]];
const PALMS: [V3, number, number, number][] = [[[X0 - 2.0, 0, -8.5], 6.2, 0.3, 0.4], [[X0 + 6.5, 0, -9], 5.4, 0.4, 2.4], [[X0 - 7.5, 0, -6.5], 5.8, 0.35, 1.2], [[X0 + 11, 0, -6], 6.5, 0.25, 3.6],
  [[X0 + 5.2, 0, 4.5], 5.6, 0.4, 3.0], [[X0 - 5.5, 0, 5.0], 6.0, 0.35, 0.2], [[X0 - 12, 0, 3], 5.2, 0.3, 1.0], [[X0 + 2.5, 0, 13.5], 5.8, 0.4, 2.0]];
const Barrio: React.FC<P> = ({f, st, cam}) => {
  const night = st.night > 0.5;
  let paper: V3 | null = null; if (st.paper) paper = chest(st, st.paper.holder, cam, 0.66);
  return (<group>
    <Sky night={st.night} at={[cam.x, 0, cam.z]} />
    {night && <Moon p={[X0 - 25, 26, -60]} cam={cam} />}
    <Ground at={[X0, 0, 0]} />
    <Grass p={[X0 - 6, 0, 1]} w={6} d={5} /><Grass p={[X0 + 7, 0, 2]} w={5} d={6} /><Grass p={[X0, 0, -11]} w={24} d={6} />
    {HUTS.map(([p, ry, lit], i) => <StiltHut key={i} p={p} ry={ry} lit={night ? lit : 0} />)}
    {PALMS.map(([p, h, lean, ry], i) => <Palm key={i} p={p} h={h} lean={lean} ry={ry} />)}
    <Fence a={[X0 - 3.5, 0, 0.6]} b={[X0 - 1.0, 0, 0.6]} n={10} /><Fence a={[X0 + 2.4, 0, 0.6]} b={[X0 + 5.0, 0, 0.6]} n={10} />
    <RoadSign p={[X0 + 1.5, 0, 0.9]} ry={-0.25} a="OSPITAL" b="40 KM" />
    <River x0={X0 - 20} x1={X0 + 20} z0={8.2} z1={16} />
    {st.laundry && <Batya p={BATYA} />}
    {st.laundry && <><Basket p={[X0 - 1.55, 0, 6.55]} r={0.3} h={0.3} laundry /><Basket p={[X0 + 1.6, 0, 6.7]} r={0.3} h={0.3} laundry /></>}
    <Clothesline a={[X0 + 2.2, 1.45, 5.2]} b={[X0 + 5.6, 1.45, 6.3]} f={f} />
    {paper && <Card p={paper} w={0.62} h={0.45} t={PT.paperTex()} cam={cam} lit />}
  </group>);
};

export const SetBefore: React.FC<P> = (p) => (p.st.loc === 'hut' ? <Hut {...p} /> : <Barrio {...p} />);
export const SetAfter: React.FC<P> = () => null;
