// ENGINE kit "barrio": Canvas2D painted textures for a 1940s Philippine barrio (bamboo, nipa thatch, sawali weave, banig, capiz,
// dirt, sky) + flat 2D story cards (baby bundle, newspaper, calendar, thermos diagram). Same rules as look/draw.ts: flat colours,
// dark warm ink (#241726), medium brightness, no crushed blacks.
import * as THREE from 'three';
import {skinOf} from '../../chars/charparts';
export const INK = '#241726';
const FONT = '"Archivo Black", Impact, "Arial Black", sans-serif';
const cv = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
const tex = (c: HTMLCanvasElement, aniso = 4) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; return t; };
export const rep = (t: THREE.Texture, x = 1, y = 1) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(x, y); t.needsUpdate = true; return t; };
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const memo = new Map<string, THREE.Texture>();
const once = (k: string, f: () => THREE.Texture) => { let t = memo.get(k); if (!t) { t = f(); memo.set(k, t); } return t; };
const fillInk = (g: CanvasRenderingContext2D, col: string, lw = 7) => { g.fillStyle = col; g.fill(); g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); };

/** vertical bamboo slats (walls): 1 tile = 1 m wide, 8 culms with nodes */
export const bambooWall = () => once('bw', () => { const [c, g] = cv(256, 256), rnd = R(5);
  for (let i = 0; i < 8; i++) { const x = i * 32, base = ['#c9a45e', '#d4b06a', '#bf9852'][i % 3];
    g.fillStyle = base; g.fillRect(x, 0, 32, 256);
    const gr = g.createLinearGradient(x, 0, x + 32, 0); gr.addColorStop(0, 'rgba(60,30,10,.28)'); gr.addColorStop(0.35, 'rgba(255,240,200,.18)'); gr.addColorStop(1, 'rgba(60,30,10,.32)'); g.fillStyle = gr; g.fillRect(x, 0, 32, 256);
    for (let n = 0; n < 3; n++) { const y = (rnd() * 0.3 + n * 0.33) * 256; g.fillStyle = 'rgba(80,45,15,.55)'; g.fillRect(x + 2, y, 28, 4); g.fillStyle = 'rgba(255,235,190,.35)'; g.fillRect(x + 2, y + 4, 28, 2); }
    g.fillStyle = 'rgba(36,23,38,.7)'; g.fillRect(x, 0, 2.5, 256); }
  return rep(tex(c)); });
/** horizontal split-bamboo floor slats with gaps */
export const bambooFloor = () => once('bf', () => { const [c, g] = cv(256, 256), rnd = R(9);
  for (let i = 0; i < 10; i++) { const y = i * 25.6; g.fillStyle = ['#b88a4a', '#c49a56', '#ad8040'][i % 3]; g.fillRect(0, y, 256, 25.6);
    g.fillStyle = 'rgba(255,235,190,.16)'; g.fillRect(0, y + 3, 256, 5);
    for (let n = 0; n < 2; n++) { const x = rnd() * 256; g.fillStyle = 'rgba(80,45,15,.45)'; g.fillRect(x, y, 4, 25); }
    g.fillStyle = 'rgba(36,23,38,.75)'; g.fillRect(0, y, 256, 3); }
  return rep(tex(c)); });
/** nipa thatch: overlapping shingle rows of dry palm leaves */
export const nipa = () => once('np', () => { const [c, g] = cv(256, 256), rnd = R(13);
  g.fillStyle = '#9c7a44'; g.fillRect(0, 0, 256, 256);
  for (let row = 0; row < 8; row++) { const y = row * 32;
    for (let k = 0; k < 70; k++) { const x = rnd() * 256, l = 26 + rnd() * 12; g.strokeStyle = ['#b8955a', '#8a6a38', '#c8a868', '#7a5a2c'][Math.floor(rnd() * 4)]; g.lineWidth = 2 + rnd() * 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 6, y + l); g.stroke(); }
    g.fillStyle = 'rgba(36,23,38,.4)'; g.fillRect(0, y + 30, 256, 3); }
  return rep(tex(c)); });
/** sawali / basket weave (over-under bamboo strips) */
export const weave = (base = '#d2ad66', dark = '#a47a3c') => once('wv' + base, () => { const [c, g] = cv(256, 256), n = 8, s = 256 / n;
  g.fillStyle = dark; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const over = (i + j) % 2 === 0, x = i * s, y = j * s;
    g.fillStyle = over ? base : '#c39c58'; if (over) g.fillRect(x + 1, y + 4, s - 2, s - 8); else g.fillRect(x + 4, y + 1, s - 8, s - 2);
    g.fillStyle = 'rgba(255,240,200,.25)'; if (over) g.fillRect(x + 1, y + 5, s - 2, 3); else g.fillRect(x + 5, y + 1, 3, s - 2);
    g.strokeStyle = 'rgba(36,23,38,.55)'; g.lineWidth = 2; g.strokeRect(over ? x + 1 : x + 4, over ? y + 4 : y + 1, over ? s - 2 : s - 8, over ? s - 8 : s - 2); }
  return rep(tex(c)); });
/** banig sleeping mat: woven buri with coloured diamond bands */
export const banig = () => once('bn', () => { const [c, g] = cv(512, 512);
  const w = weave('#e2c88a', '#c8a660').image as HTMLCanvasElement; for (let x = 0; x < 512; x += 256) for (let y = 0; y < 512; y += 256) g.drawImage(w, x, y);
  for (const [y, col] of [[70, '#b2391f'], [256, '#2f6f73'], [442, '#b2391f']] as [number, string][]) {
    g.fillStyle = col; g.globalAlpha = 0.85; for (let x = 0; x < 512; x += 48) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + 24, y - 22); g.lineTo(x + 48, y); g.lineTo(x + 24, y + 22); g.closePath(); g.fill(); } g.globalAlpha = 1;
    g.fillRect(0, y - 30, 512, 6); g.fillRect(0, y + 24, 512, 6); }
  g.lineWidth = 14; g.strokeStyle = '#8a5a32'; g.strokeRect(7, 7, 498, 498);
  return tex(c); });
/** capiz shell window panel: grid of pearly squares in a wood lattice */
export const capiz = () => once('cz', () => { const [c, g] = cv(256, 256), n = 6, s = 256 / n;
  g.fillStyle = '#6b4a2a'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const gr = g.createLinearGradient(i * s, j * s, i * s + s, j * s + s); gr.addColorStop(0, '#f6efe2'); gr.addColorStop(1, '#d9cdb8'); g.fillStyle = gr; g.fillRect(i * s + 5, j * s + 5, s - 10, s - 10); }
  g.lineWidth = 8; g.strokeStyle = INK; g.strokeRect(4, 4, 248, 248); return tex(c); });
/** packed dirt yard */
export const dirt = (base = '#a88a62') => once('dt' + base, () => { const [c, g] = cv(256, 256), rnd = R(21);
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let k = 0; k < 1600; k++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '60,40,20' : '255,240,210'},${rnd() * 0.18})`; g.fillRect(rnd() * 256, rnd() * 256, 3, 3); }
  for (let k = 0; k < 40; k++) { g.fillStyle = 'rgba(60,40,20,.25)'; g.beginPath(); g.ellipse(rnd() * 256, rnd() * 256, 3 + rnd() * 5, 2 + rnd() * 3, 0, 0, 7); g.fill(); }
  return rep(tex(c)); });
export const grass = () => once('gr', () => { const [c, g] = cv(256, 256), rnd = R(31);
  g.fillStyle = '#5f8a3e'; g.fillRect(0, 0, 256, 256);
  for (let k = 0; k < 900; k++) { const x = rnd() * 256, y = rnd() * 256; g.strokeStyle = rnd() < 0.5 ? 'rgba(40,70,25,.5)' : 'rgba(170,210,110,.4)'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 6, y - 8 - rnd() * 6); g.stroke(); }
  return rep(tex(c)); });
export const water = () => once('wt', () => { const [c, g] = cv(256, 256), rnd = R(41);
  g.fillStyle = '#4f93a8'; g.fillRect(0, 0, 256, 256);
  for (let k = 0; k < 60; k++) { const x = rnd() * 256, y = rnd() * 256, l = 20 + rnd() * 40; g.strokeStyle = 'rgba(230,248,255,.55)'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 4, x + l, y); g.stroke(); }
  return rep(tex(c)); });
/** palm frond (alpha cut-out): midrib + leaflets, base at the left */
export const frond = () => once('fr', () => { const [c, g] = cv(512, 128);
  g.lineCap = 'round';
  for (let i = 0; i < 26; i++) { const x = 30 + i * 18, l = 52 * Math.sin(Math.PI * (0.15 + 0.85 * i / 26)) + 6;
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x, 64); g.quadraticCurveTo(x + 14, 64 + s * l * 0.5, x + 22, 64 + s * l); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); g.lineWidth = 6; g.strokeStyle = i % 2 ? '#4f8a3a' : '#5f9a44'; g.stroke(); } }
  g.beginPath(); g.moveTo(0, 64); g.lineTo(500, 64); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); g.lineWidth = 4; g.strokeStyle = '#8aa848'; g.stroke();
  return tex(c); });
/** sky gradient (vertical), optional stars */
export const skyTex = (top: string, mid: string, bot: string, stars = 0) => once(`sky${top}${mid}${bot}${stars}`, () => { const [c, g] = cv(2048, 1024), rnd = R(55);
  const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, top); gr.addColorStop(0.5, mid); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024);
  for (let k = 0; k < stars; k++) { const y = rnd() * 470; g.fillStyle = `rgba(255,250,230,${0.45 + rnd() * 0.55})`; g.beginPath(); g.arc(rnd() * 2048, y, rnd() < 0.12 ? 2.4 : 1.3, 0, 7); g.fill(); }
  return tex(c); });
/** soft round glow (alpha) for lamp halos / moon halo / warm basket glow */
export const glow = (col = '255,190,110') => once('gl' + col, () => { const [c, g] = cv(128, 128), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, `rgba(${col},.9)`); gr.addColorStop(0.35, `rgba(${col},.35)`); gr.addColorStop(1, `rgba(${col},0)`); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); const t = tex(c); return t; });
/** lamp flame (alpha) */
export const flame = () => once('fl', () => { const [c, g] = cv(64, 128);
  g.beginPath(); g.moveTo(32, 6); g.bezierCurveTo(52, 50, 52, 100, 32, 120); g.bezierCurveTo(12, 100, 12, 50, 32, 6); g.closePath(); g.fillStyle = '#ffb43a'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#d0532f'; g.stroke();
  g.beginPath(); g.moveTo(32, 40); g.bezierCurveTo(42, 70, 42, 100, 32, 112); g.bezierCurveTo(22, 100, 22, 70, 32, 40); g.closePath(); g.fillStyle = '#fff2b0'; g.fill();
  return tex(c); });

/** draped cloth: cream with soft vertical folds and a darker hem */
export const cloth = () => once('cloth', () => { const [c, g] = cv(256, 256), rnd = R(61);
  g.fillStyle = '#ece0c4'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 9; i++) { const x = i * 28 + rnd() * 10, gr = g.createLinearGradient(x, 0, x + 26, 0); gr.addColorStop(0, 'rgba(120,90,50,0)'); gr.addColorStop(0.5, 'rgba(120,90,50,.28)'); gr.addColorStop(1, 'rgba(120,90,50,0)');
    g.fillStyle = gr; g.beginPath(); g.moveTo(x + 10, 40); g.lineTo(x + 26, 256); g.lineTo(x - 4, 256); g.closePath(); g.fill(); }
  g.fillStyle = '#b2391f'; g.fillRect(0, 226, 256, 12); g.fillStyle = '#f2b234'; g.fillRect(0, 240, 256, 5);
  return tex(c); });

// ---------------- flat story cards ----------------
/** the swaddled baby: a horizontal bundle, head on the left. mood: sleep / cold (shivering, blue lips) / happy */
export const babyTex = (mood: 'sleep' | 'cold' | 'happy') => once('baby' + mood, () => { const [c, g] = cv(512, 300); g.lineJoin = g.lineCap = 'round';
  // blanket bundle
  g.beginPath(); g.moveTo(120, 70); g.bezierCurveTo(260, 40, 430, 70, 480, 150); g.bezierCurveTo(470, 235, 300, 262, 150, 240); g.bezierCurveTo(80, 225, 60, 110, 120, 70); g.closePath();
  fillInk(g, mood === 'cold' ? '#dfe6f0' : '#f6eedc', 12);
  g.save(); g.clip(); g.strokeStyle = mood === 'cold' ? 'rgba(80,110,160,.35)' : 'rgba(208,83,47,.3)'; g.lineWidth = 10; for (let x = 140; x < 500; x += 46) { g.beginPath(); g.moveTo(x, 40); g.lineTo(x - 40, 270); g.stroke(); } g.restore();
  g.beginPath(); g.moveTo(230, 82); g.bezierCurveTo(300, 140, 300, 200, 240, 238); g.lineWidth = 7; g.strokeStyle = 'rgba(36,23,38,.45)'; g.stroke();
  // head (white ball, like everybody) + tiny tuft
  g.beginPath(); g.arc(150, 140, 78, 0, 7); fillInk(g, skinOf('nanay'), 12);
  g.beginPath(); g.moveTo(150, 64); g.quadraticCurveTo(168, 48, 176, 66); g.lineWidth = 7; g.strokeStyle = INK; g.stroke();
  g.fillStyle = 'rgba(232,110,100,.25)'; g.beginPath(); g.ellipse(112, 168, 16, 10, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(190, 168, 16, 10, 0, 0, 7); g.fill();
  g.strokeStyle = INK; g.fillStyle = INK; g.lineWidth = 7;
  if (mood === 'happy') { for (const x of [124, 178]) { g.beginPath(); g.arc(x, 140, 12, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); }
    g.beginPath(); g.arc(151, 168, 20, 0.15, Math.PI - 0.15); g.closePath(); g.fillStyle = '#6a1e2a'; g.fill(); g.stroke(); }
  else { for (const x of [124, 178]) { g.beginPath(); g.arc(x, 136, 12, 0.2, Math.PI - 0.2); g.stroke(); }
    if (mood === 'cold') { g.beginPath(); g.moveTo(132, 182); for (let i = 1; i <= 6; i++) g.lineTo(132 + i * 7, 182 + (i % 2 ? -6 : 0)); g.strokeStyle = '#5a6aa8'; g.stroke();
      g.strokeStyle = 'rgba(120,170,230,.9)'; g.lineWidth = 5; for (const [x, y] of [[58, 100], [52, 150], [60, 200], [242, 92], [250, 140]]) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + (x < 150 ? -14 : 14), y - 6); g.stroke(); } }
    else { g.beginPath(); g.arc(151, 176, 10, 0.3, Math.PI - 0.3); g.stroke(); } }
  return tex(c); });
/** newspaper front page: headline + photo of the older doctor (grey bun, glasses) */
export const paperTex = () => once('paper', () => { const [c, g] = cv(768, 560), rnd = R(77);
  g.fillStyle = '#f2ead8'; g.fillRect(0, 0, 768, 560); g.lineWidth = 10; g.strokeStyle = INK; g.strokeRect(5, 5, 758, 550);
  g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `900 46px ${FONT}`; g.fillText('ANG BALITA', 384, 46); g.fillRect(24, 74, 720, 5);
  const head = (t: string, y: number) => { let fs = 64; g.font = `900 ${fs}px ${FONT}`; while (g.measureText(t).width > 700) { fs -= 2; g.font = `900 ${fs}px ${FONT}`; } g.fillText(t, 384, y); };
  head('UNANG BABAENG', 122); head('NATIONAL SCIENTIST!', 192);
  // photo box
  g.fillStyle = '#d8ccb4'; g.fillRect(36, 240, 300, 290); g.strokeRect(36, 240, 300, 290);
  g.beginPath(); g.moveTo(80, 530); g.quadraticCurveTo(186, 400, 292, 530); g.closePath(); fillInk(g, '#f6f3ec', 7);
  g.beginPath(); g.arc(186, 345, 72, 0, 7); fillInk(g, skinOf('feold'), 8);
  g.beginPath(); g.arc(186, 262, 30, 0, 7); fillInk(g, '#d8d4dc', 7);
  g.beginPath(); g.ellipse(186, 300, 76, 34, 0, Math.PI, 0); fillInk(g, '#d8d4dc', 7);
  for (const x of [160, 212]) { g.beginPath(); g.arc(x, 348, 17, 0, 7); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); g.beginPath(); g.arc(x, 348, 4, 0, 7); g.fillStyle = INK; g.fill(); }
  g.beginPath(); g.arc(186, 378, 16, 0.3, Math.PI - 0.3); g.lineWidth = 6; g.stroke();
  g.font = `900 24px ${FONT}`; g.fillStyle = INK; g.fillText('DR. FE DEL MUNDO', 186, 512 - 0);
  // columns of text (grey bars)
  for (let col = 0; col < 2; col++) for (let y = 250; y < 530; y += 18) { const w = 170 - rnd() * 40; g.fillStyle = 'rgba(36,23,38,.45)'; g.fillRect(360 + col * 196, y, w, 8); }
  return tex(c, 8); });
/** wall calendar page with a Tagalog day name */
export const calTex = (day: string) => once('cal' + day, () => { const [c, g] = cv(256, 320);
  g.fillStyle = '#fbf3e0'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#b2391f'; g.fillRect(0, 0, 256, 78);
  g.lineWidth = 10; g.strokeStyle = INK; g.strokeRect(5, 5, 246, 310);
  g.fillStyle = '#fff'; g.font = `900 40px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ARAW', 128, 42);
  let fs = 74; g.font = `900 ${fs}px ${FONT}`; while (g.measureText(day).width > 220) { fs -= 3; g.font = `900 ${fs}px ${FONT}`; }
  g.fillStyle = INK; g.fillText(day, 128, 200); return tex(c); });
/** road sign board: arrow pointing right */
export const signTex = (a: string, b: string) => once('sg' + a + b, () => { const [c, g] = cv(768, 300);
  g.beginPath(); g.moveTo(20, 30); g.lineTo(620, 30); g.lineTo(748, 150); g.lineTo(620, 270); g.lineTo(20, 270); g.closePath(); fillInk(g, '#f2e3c0', 14);
  g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 92px ${FONT}`; g.fillText(a, 340, 110); g.font = `900 70px ${FONT}`; g.fillStyle = '#b2391f'; g.fillText(b, 340, 210);
  return tex(c, 8); });
/** "thermos" cut-away diagram card: two walls, trapped air between, heat arrows inside */
export const diagramTex = () => once('diag', () => { const [c, g] = cv(512, 560); g.lineJoin = g.lineCap = 'round';
  g.fillStyle = '#fbf3e0'; g.beginPath(); g.roundRect(8, 8, 496, 544, 30); g.fill(); g.lineWidth = 12; g.strokeStyle = INK; g.stroke();
  const cx = 256, cy = 300;
  g.beginPath(); g.ellipse(cx, cy, 200, 190, 0, 0, 7); g.fillStyle = '#c8a050'; g.fill(); g.lineWidth = 10; g.strokeStyle = INK; g.stroke();
  g.beginPath(); g.ellipse(cx, cy, 168, 158, 0, 0, 7); g.fillStyle = '#cfe4f2'; g.fill(); g.stroke();
  g.setLineDash([10, 12]); g.lineWidth = 4; g.strokeStyle = '#5a7fa8'; g.beginPath(); g.ellipse(cx, cy, 150, 140, 0, 0, 7); g.stroke(); g.setLineDash([]);
  g.beginPath(); g.ellipse(cx, cy, 130, 120, 0, 0, 7); g.fillStyle = '#d6b36a'; g.fill(); g.lineWidth = 10; g.strokeStyle = INK; g.stroke();
  g.beginPath(); g.ellipse(cx, cy, 104, 96, 0, 0, 7); g.fillStyle = '#ffd9a0'; g.fill(); g.stroke();
  g.strokeStyle = '#d0532f'; g.lineWidth = 10;
  for (const a of [0, 2.1, 4.2]) { const x = cx + Math.cos(a) * 40, y = cy + Math.sin(a) * 36; g.beginPath(); g.moveTo(x - 18, y + 30); g.bezierCurveTo(x - 30, y + 10, x + 4, y + 4, x - 6, y - 24); g.stroke(); g.beginPath(); g.moveTo(x - 18, y - 22); g.lineTo(x - 6, y - 30); g.lineTo(x + 4, y - 16); g.stroke(); }
  g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 44px ${FONT}`; g.fillText('HANGIN = PANANGGA', cx, 58);
  return tex(c, 8); });
