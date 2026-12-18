// "Basket ng Labahan" light story: oil-lamp night in the hut -> blue dawn -> warm morning; moonlit barrio; bright day at the river.
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import type {StoryLight} from '../../engine/render/Video';
import {stage, GASERA, X0} from './stage';
export const TOD: [number, Tod][] = [[0, 'day']];
export const INTERIOR = {shots: [] as string[], centre: [0, 0] as [number, number], pool: [0, 0, 0] as [number, number, number],
  lamp: [0, 2.3, 0] as [number, number, number], lampPt: [0, 2.25, 0] as [number, number, number], cool: [0, 2.2, 0] as [number, number, number], warm: [0, 2.7, 0] as [number, number, number]};
export const MOOD = (_f: number) => 0;

const mix = (a: string, b: string, t: number) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), Math.max(0, Math.min(1, t))).getHexString();
const lin = (a: number, b: number, t: number) => a + (b - a) * Math.max(0, Math.min(1, t));

export function LIGHT(f: number, _rt: number): StoryLight {
  const st = stage(f);
  if (st.loc === 'barrio') {
    if (st.night > 0.5) return {bg: '#0a0f2e', amb: '#5a6aa8', ambI: 0.45, skyFill: '#4a5a98', groundFill: '#2a2030', hemiI: 0.9, sun: '#b0c0ff', sunI: 1.6, sunOff: [-6, 10, -8],
      tint: '#c4ccec', shadows: false, points: [{p: [X0 - 4.0, 1.6, -4.2], col: '#ffb054', I: 6, d: 6}, {p: [X0 + 8.6, 1.6, -1.4], col: '#ffb054', I: 5, d: 6}]};
    return {bg: '#8fc0ec', amb: '#ffffff', ambI: 0.3, skyFill: '#a9c4ee', groundFill: '#c9a983', hemiI: 1.0, sun: '#fff1da', sunI: 3.3, sunOff: [6, 10, 8], tint: '#ffffff'};
  }
  // hut: d = dawn 0..1, lamp = gasera flame 0..1
  const d = st.dawn, L = st.lamp, cold = st.baby?.mood === 'cold' ? 1 : 0;
  const lampPt = {p: [GASERA[0], GASERA[1] + 0.3, GASERA[2] + 0.15] as [number, number, number], col: '#ffae52', I: 9 * L, d: 7};
  const fill = {p: [0.2, 1.9, 1.6] as [number, number, number], col: mix('#ffcf9a', '#fff4e4', d), I: lin(2.2, 1.2, d), d: 8};
  const glow = st.bk.glow > 0.05 ? [{p: [0.15, 0.9, -0.85] as [number, number, number], col: '#ffc070', I: 2.5 * st.bk.glow, d: 3}] : [];
  return {
    bg: mix('#0d1330', '#f0c890', d), amb: mix('#4a5088', '#fff0dc', d), ambI: lin(0.5, 0.45, d), skyFill: mix('#5a6aa8', '#bcd0f0', d), groundFill: mix('#3a2a20', '#c9a983', d), hemiI: lin(0.7, 0.9, d),
    sun: mix('#9fb0ff', '#ffd7a0', d), sunI: lin(0.5, 2.6, d), sunOff: [-1.5, 5, -9],
    tint: cold ? '#dfe2f4' : mix('#f6d6ae', '#fff6ea', d), shadows: d > 0.5,
    points: [...(L > 0.02 ? [lampPt] : []), fill, ...glow],
  };
}

/** Pinoy look: each character's own skin tone (references/08). 'white' = classic white ball heads. */
export const SKIN = 'look';
