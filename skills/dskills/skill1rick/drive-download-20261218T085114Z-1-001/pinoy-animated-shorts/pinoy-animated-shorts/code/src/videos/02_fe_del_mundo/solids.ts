// "Basket ng Labahan" solids for the checkers (camera must not enter, people must not walk through) + gate waivers.
import {X0, PAPAG} from './stage';
type Box = [number, number, number, number, number, number, string];
const HUT: Box[] = [
  [-2.7, 2.7, 0, 2.1, -2.3, -2.16, 'hut back wall'], [-2.7, -2.56, 0, 2.1, -2.2, 2.2, 'hut left wall'], [2.56, 2.7, 0, 2.1, -2.2, 2.2, 'hut right wall'],
  [PAPAG[0] - 0.65, PAPAG[0] + 0.65, 0, 0.36, PAPAG[2] - 0.31, PAPAG[2] + 0.31, 'papag'], [-1.35, -0.45, 0, 0.41, -2.0, -1.5, 'dulang'],
  [1.59, 2.31, 0, 1.06, -1.63, -1.17, 'incubator'], [-2.7, 2.7, 2.3, 3.4, -2.5, 2.5, 'hut roof'],
];
const EXT: Box[] = [
  [X0 - 5.9, X0 - 3.1, 0, 3.5, -6.8, -4.2, 'hut A'], [X0 + 2.4, X0 + 5.2, 0, 3.5, -8.3, -5.7, 'hut B'], [X0 + 7.1, X0 + 9.9, 0, 3.5, -3.8, -1.2, 'hut C'],
  [X0 - 0.45, X0 + 0.45, 0, 0.3, 6.15, 7.05, 'batya'], [X0 - 1.85, X0 - 1.25, 0, 0.35, 6.25, 6.85, 'laundry basket L'], [X0 + 1.3, X0 + 1.9, 0, 0.35, 6.4, 7.0, 'laundry basket R'],
];
export const SOLIDS: Box[] = [...HUT, ...EXT];
export const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0);
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
