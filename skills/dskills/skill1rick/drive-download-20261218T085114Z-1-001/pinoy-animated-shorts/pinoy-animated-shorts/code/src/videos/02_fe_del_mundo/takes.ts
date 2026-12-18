// "Basket ng Labahan" camera: one continuous take per beat; keys name a subject + size + angle, the engine solves the framing.
// Pushes land on the noun / verb; hard cuts only at location / time changes (hut <-> barrio) and the punchline.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {X0, DIAG} from './stage';
export const PROPS: Props = {
  basket: [[0.15, 0.52, -0.95], [0.32, 0.2, 0.32]], baskets2: [[0.46, 0.5, -0.95], [0.66, 0.2, 0.32]], baby: [[0.15, 0.66, -0.93], [0.22, 0.1, 0.14]],
  machine: [[1.95, 0.65, -1.4], [0.45, 0.65, 0.3]], room: [[0.2, 0.95, -1.6], [1.2, 0.55, 0.45]], thermos: [[-0.68, 0.58, -1.75], [0.1, 0.18, 0.1]],
  diagram: [DIAG, [0.32, 0.34, 0.05]], hut: [[X0 - 4.2, 1.7, -3.7], [1.6, 1.4, 0.3]], floorplug: [[1.25, 0.15, -1.5], [0.4, 0.15, 0.25]], machinearea: [[1.55, 0.55, -1.45], [0.8, 0.55, 0.35]], wallspot: [[1.45, 0.75, -2.1], [0.3, 0.3, 0.05]],
  lampbasket: [[-0.45, 0.7, -1.35], [0.8, 0.4, 0.45]], calendar: [[0.95, 1.3, -2.15], [0.3, 0.3, 0.05]],
  huts: [[X0, 2.2, -5], [7, 2.2, 3]], sign: [[X0 + 1.85, 1.35, 0.95], [0.7, 0.35, 0.15]], paper: [[X0 + 1.4, 0.48, 2.5], [0.32, 0.24, 0.08]],
  lbasket: [[X0 - 1.55, 0.25, 6.55], [0.35, 0.25, 0.35]], batya: [[X0, 0.2, 6.6], [0.5, 0.2, 0.5]],
};
export const TAKES: Take[] = [
  {name: 'hook', why: 'she holds the baby; tilt down with it into the basket, push in on "labahan"', keys: [
    K(R.hook, ['fe', 'prop:basket'], 'MS', 12, 10, 36, {push: 1.05}),
    K(T('hook', 'basket'), 'prop:basket', 'MCU', 18, 38, 34, {move: 'arc', dur: 0.9, push: 1.08})]},
  {name: 'barrio', why: 'cut: night barrio from above, drift down to the hospital sign', keys: [
    K(R.barrio, 'prop:hut', 'MS', 20, 12, 40, {crane: -6, push: 1.05}),
    K(T('barrio', 'walang'), 'prop:sign', 'MS', 12, 6, 36, {move: 'arc', dur: 1.0, push: 1.06})]},
  {name: 'saksakan', why: 'cut: inside, the city incubator; she holds the plug to a bamboo wall with no socket', keys: [
    K(R.saksakan, ['fe', 'prop:machine'], 'MS', -15, 8, 38, {push: 1.05}),
    K(T('saksakan', 'kailangan'), ['hand:fe', 'prop:wallspot'], 'MCU', -15, 4, 36, {move: 'arc', dur: 0.7, push: 1.08})]},
  {name: 'build', why: 'travel: her -> the two baskets -> nesting from above -> bottles', keys: [
    K(R.build, ['fe', 'prop:basket'], 'MS', 15, 12, 38),
    K(T('build', 'bamboo'), 'prop:baskets2', 'MCU', 20, 20, 40, {move: 'arc', dur: 0.8}),
    K(T('build', 'isinuksok'), 'prop:baskets2', 'MCU', -5, 22, 44, {move: 'arc', dur: 0.8, push: 1.06}),
    K(T('build', 'hot'), ['fe', 'prop:basket'], 'MS', -20, 14, 40, {move: 'arc', dur: 0.9})]},
  {name: 'doubt', why: 'the three doubters; the camera travels to each speaker on his / her line', keys: [
    K(R.doubt, ['lolo', 'aling', 'mang'], 'FS', 8, 8, 38),
    K(T('doubt', 'doktor'), 'lolo', 'MCU', 22, 4, 36, {move: 'arc', dur: 0.7}),
    K(T('doubt', 'labada'), 'aling', 'MCU', 12, 4, 36, {move: 'arc', dur: 0.6}),
    K(T('doubt', 'mamamatay'), 'mang', 'MCU', 30, 4, 36, {move: 'arc', dur: 0.6})]},
  {name: 'cold', why: 'cut: close on the shivering baby, slow push', keys: [
    K(R.cold, 'prop:baby', 'CU', 0, 40, 34, {push: 1.1})]},
  {name: 'time', why: 'one wide frame of the room while the lamp burns down, dawn comes, the calendar flips to LINGGO', keys: [
    K(R.time, 'prop:lampbasket', 'MCU', 15, 14, 40, {push: 1.05}),
    K(T('time', 'isang', 3), 'prop:calendar', 'MCU', -5, 2, 36, {move: 'dolly', dur: 0.5})]},
  {name: 'warm', why: 'baby wakes happy; pull back to both women on "nabuhay"', keys: [
    K(R.warm, 'prop:baby', 'CU', -10, 42, 34, {push: 1.06}),
    K(T('warm', 'nabuhay'), ['fe', 'prop:basket'], 'MS', 10, 10, 40, {move: 'arc', dur: 0.6})]},
  {name: 'thermos', why: 'basket -> thermos -> diagram -> bottles -> plug -> covered machine -> basket', keys: [
    K(R.thermos, 'prop:basket', 'MCU', 15, 30, 36),
    K(T('thermos', 'thermos'), 'prop:thermos', 'CU', 5, 8, 34, {move: 'arc', dur: 0.7}),
    K(T('thermos', 'hangin'), 'prop:diagram', 'MCU', 0, 4, 36, {move: 'dolly', dur: 0.6}),
    K(T('thermos', 'bote'), 'prop:basket', 'MCU', -10, 35, 36, {move: 'arc', dur: 0.7}),
    K(T('thermos', 'kuryente'), 'prop:machinearea', 'MS', 10, 16, 40, {move: 'arc', dur: 0.6}),
    K(T('thermos', 'makina'), 'prop:machine', 'WS', 5, 8, 40, {move: 'arc', dur: 0.6, push: 1.04}),
    K(T('thermos', 'kawayan'), 'prop:basket', 'MCU', 0, 32, 36, {move: 'arc', dur: 0.6, push: 1.08})]},
  {name: 'laughed', why: 'cut: day, the doubters laughing in the yard', keys: [
    K(R.laughed, ['lolo', 'aling', 'mang'], 'MS', 0, 6, 38, {push: 1.06})]},
  {name: 'news', why: 'the paperboy walks in; push to the headline, back to the shocked faces', keys: [
    K(R.news, ['paperboy', 'lolo', 'aling', 'mang'], 'FS', 10, 6, 40),
    K(T('news', 'national'), 'prop:paper', 'MCU', 5, 4, 34, {move: 'dolly', dur: 0.6}),
    K(T('news', '99'), ['lolo', 'aling', 'mang'], 'MS', -5, 6, 38, {move: 'arc', dur: 0.6})]},
  {name: 'laundry', why: 'cut: lolo at the tub; the basket full of laundry; pull back to the whole river bank on "labahan"', keys: [
    K(R.laundry, 'lolo', 'MCU', 15, 6, 36),
    K(T('laundry', 'basket'), 'prop:lbasket', 'MCU', 10, 25, 36, {move: 'arc', dur: 0.6}),
    K(T('laundry', 'labahan'), ['lolo', 'aling', 'mang', 'prop:batya'], 'WS', 5, 18, 40, {move: 'arc', dur: 0.5})]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
