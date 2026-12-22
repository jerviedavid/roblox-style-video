import { summit, fabrication, aiRoom, diplomacy } from './assets.js';

const canvas = document.createElement('canvas');
canvas.width = 1080; canvas.height = 1920;
document.body.appendChild(canvas);
const c = canvas.getContext('2d', { alpha: false });
const timeline = await (await fetch('./timeline.json')).json();
const segments = timeline.segments;
const scenes = [summit, summit, fabrication, fabrication, aiRoom, diplomacy, diplomacy];
const labels = [
  ['THE CHIP', 'DIPLOMACY'],
  ['A MIAMI', 'MEETING'],
  ['MORE CHIP', 'EXPORTS?'],
  ['THE EXPORT', 'CONTROLS'],
  ['AI RISKS', '& GOVERNANCE'],
  ['WHAT IS', 'ACTUALLY KNOWN?'],
  ['THE NEXT', 'CHAPTER']
];

function box(x, y, w, h, color) { c.fillStyle = color; c.fillRect(x, y, w, h); }
function label(value, x, y, font, color, align = 'left') {
  c.fillStyle = color; c.font = font; c.textAlign = align; c.fillText(value, x, y); c.textAlign = 'left';
}
function splitCaption(value) {
  const words = value.split(/\s+/), chunks = [];
  while (words.length) {
    let chunk = words.splice(0, 6);
    if (words.length === 1) chunk.push(...words.splice(0, 1));
    chunks.push(chunk.join(' '));
  }
  return chunks;
}
function captionFor(segment, seconds) {
  if (seconds < segment.start || seconds > segment.end) return '';
  const parts = splitCaption(segment.text);
  const weights = parts.map(p => p.length);
  const total = weights.reduce((a, b) => a + b, 0);
  let position = (seconds - segment.start) / (segment.end - segment.start) * total;
  for (let i = 0; i < parts.length; i++) {
    position -= weights[i];
    if (position <= 0) return parts[i];
  }
  return parts[parts.length - 1];
}
function wrap(value, maxWidth) {
  const lines = [];
  let line = '';
  for (const word of value.split(' ')) {
    const trial = line ? `${line} ${word}` : word;
    if (c.measureText(trial).width > maxWidth && line) { lines.push(line); line = word; }
    else line = trial;
  }
  if (line) lines.push(line);
  return lines;
}
window.renderFrame = frame => {
  const seconds = frame / 30;
  let index = segments.findIndex((s, i) => seconds < (segments[i + 1]?.start ?? timeline.duration));
  if (index < 0) index = segments.length - 1;
  const segment = segments[index], elapsed = seconds - segment.start;
  c.save();
  scenes[index](c, seconds);
  c.restore();
  // Paper-toned editorial framing keeps reconstructed scenes distinct from real footage.
  box(0, 0, 1080, 310, '#f0e2c4');
  box(0, 0, 1080, 19, '#b14d3c');
  label('THE WORLD REPORT', 70, 79, 'bold 31px Arial, sans-serif', '#a34037');
  label('NEWS EXPLAINED', 1008, 79, 'bold 23px Arial, sans-serif', '#756a59', 'right');
  box(70, 99, 940, 3, '#c7b38d');
  label(labels[index][0], 70, 185, 'bold 76px Georgia, serif', '#213b46');
  label(labels[index][1], 70, 269, 'bold 76px Georgia, serif', '#213b46');
  box(0, 1400, 1080, 520, '#172d3a');
  box(68, 1458, 14, 215, '#d2a864');
  label('ILLUSTRATED RECONSTRUCTION', 1009, 1460, 'bold 21px Arial, sans-serif', '#c4b391', 'right');
  const caption = captionFor(segment, seconds).replace(/\bA I\b/g, 'AI');
  c.font = 'bold 52px Arial, sans-serif';
  const lines = caption ? wrap(caption, 870) : [];
  lines.forEach((line, i) => label(line, 110, 1547 + i * 70, 'bold 52px Arial, sans-serif', '#fff4da'));
  box(70, 1741, 940, 2, '#577078');
  label(index <= 2 ? 'SOURCE: XINHUA / CHINESE STATE MEDIA' : 'A NEWS EXPLAINER  •  DECEMBER 2026', 70, 1793, 'bold 22px Arial, sans-serif', '#d2c3a2');
  label(`${String(index + 1).padStart(2, '0')} / 07`, 1010, 1793, 'bold 22px Arial, sans-serif', '#d2c3a2', 'right');
  box(70, 1830, 940, 5, '#465f66');
  box(70, 1830, 940 * Math.max(0, Math.min(1, seconds / timeline.duration)), 5, '#d2a864');
};
window.renderFrame(0);
window.ready = true;
