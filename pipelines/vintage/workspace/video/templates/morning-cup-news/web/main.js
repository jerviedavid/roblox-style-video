import { summit, fabrication, aiRoom, diplomacy } from './assets.js';

const canvas = document.createElement('canvas');
canvas.width = 1080; canvas.height = 1920;
document.body.appendChild(canvas);
const c = canvas.getContext('2d', { alpha: false });
const scenes = { summit, fabrication, aiRoom, diplomacy };

async function loadJSON(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Could not load ${path}: HTTP ${response.status}`);
  return response.json();
}

const [timeline, story] = await Promise.all([loadJSON('./timeline.json'), loadJSON('./story.json')]);
if (!Number.isFinite(timeline.duration) || timeline.duration <= 0 ||
    !Array.isArray(timeline.segments) || !timeline.segments.length || !Array.isArray(story.segments)) {
  throw new Error('A positive timeline duration and non-empty narration and story segments are required.');
}
const segments = timeline.segments;
const cards = new Map();
for (const card of story.segments) {
  if (!card || typeof card.id !== 'string' || cards.has(card.id) || !Object.hasOwn(scenes, card.scene) ||
      !Array.isArray(card.headline) || card.headline.length !== 2 ||
      card.headline.some(line => typeof line !== 'string' || !line.trim()) ||
      typeof card.source !== 'string' || !card.source.trim()) {
    throw new Error(`Invalid or duplicate story card: ${card?.id}`);
  }
  for (const [person, animation] of Object.entries(card.characters ?? {})) {
    if (!['trump', 'xi'].includes(person) ||
        !['neutral', 'happy', 'concerned'].includes(animation.expression) ||
        !['idle', 'gesture'].includes(animation.gesture)) {
      throw new Error(`Invalid character animation for ${card.id}: ${person}`);
    }
  }
  cards.set(card.id, card);
}
const seen = new Set();
segments.forEach((segment, i) => {
  if (!segment || typeof segment.id !== 'string' || seen.has(segment.id) || !cards.has(segment.id) ||
      typeof segment.text !== 'string' || !segment.text.trim() ||
      !Number.isFinite(segment.start) || !Number.isFinite(segment.end) ||
      segment.start < 0 || segment.end <= segment.start || segment.end > timeline.duration ||
      (i > 0 && segment.start < segments[i - 1].end)) {
    throw new Error(`Invalid, overlapping, duplicate, or unmatched narration segment: ${segment?.id}`);
  }
  seen.add(segment.id);
});
if (cards.size !== segments.length) throw new Error('Every story card must match one narration segment.');

function box(x, y, w, h, color) { c.fillStyle = color; c.fillRect(x, y, w, h); }
function label(value, x, y, font, color, align = 'left', maxWidth) {
  c.fillStyle = color; c.font = font; c.textAlign = align;
  c.fillText(value, x, y, maxWidth); c.textAlign = 'left';
}
function captionFor(segment, seconds) {
  if (seconds < segment.start || seconds > segment.end) return '';
  const words = segment.text.replace(/\bA I\b/g, 'AI').split(/\s+/), chunks = [];
  while (words.length) {
    const chunk = words.splice(0, 6);
    if (words.length === 1) chunk.push(...words.splice(0, 1));
    chunks.push(chunk.join(' '));
  }
  const weights = chunks.map(chunk => chunk.length);
  let position = (seconds - segment.start) / (segment.end - segment.start) * weights.reduce((a, b) => a + b, 0);
  return chunks.find((chunk, i) => (position -= weights[i]) <= 0) ?? chunks[chunks.length - 1];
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
function watermark() {
  c.save();
  c.globalAlpha = .9;
  box(743, 333, 300, 58, '#172d3a');
  label('☕  MORNING CUP NEWS', 893, 371, 'bold 20px Arial, sans-serif', '#fff4da', 'center', 278);
  c.restore();
}

window.renderFrame = frame => {
  const seconds = frame / 30;
  let index = segments.findIndex((segment, i) => seconds < (segments[i + 1]?.start ?? timeline.duration));
  if (index < 0) index = segments.length - 1;
  const segment = segments[index], card = cards.get(segment.id);
  c.save();
  scenes[card.scene](c, seconds, { ...card.sceneOptions, ...card.characters });
  c.restore();
  box(0, 0, 1080, 310, '#f0e2c4');
  box(0, 0, 1080, 19, '#b14d3c');
  label('MORNING CUP NEWS', 70, 79, 'bold 31px Arial, sans-serif', '#a34037');
  label('NEWS EXPLAINED', 1008, 79, 'bold 23px Arial, sans-serif', '#756a59', 'right');
  box(70, 99, 940, 3, '#c7b38d');
  label(card.headline[0], 70, 185, 'bold 76px Georgia, serif', '#213b46', 'left', 940);
  label(card.headline[1], 70, 269, 'bold 76px Georgia, serif', '#213b46', 'left', 940);
  watermark();
  box(0, 1400, 1080, 520, '#172d3a');
  box(68, 1458, 14, 215, '#d2a864');
  label('ILLUSTRATED RECONSTRUCTION', 1009, 1460, 'bold 21px Arial, sans-serif', '#c4b391', 'right');
  const caption = captionFor(segment, seconds);
  c.font = 'bold 52px Arial, sans-serif';
  const lines = caption ? wrap(caption, 870) : [];
  lines.forEach((line, i) => label(line, 110, 1547 + i * 70, 'bold 52px Arial, sans-serif', '#fff4da', 'left', 870));
  box(70, 1741, 940, 2, '#577078');
  label(card.source, 70, 1793, 'bold 22px Arial, sans-serif', '#d2c3a2', 'left', 800);
  label(`${String(index + 1).padStart(2, '0')} / ${String(segments.length).padStart(2, '0')}`,
    1010, 1793, 'bold 22px Arial, sans-serif', '#d2c3a2', 'right');
  box(70, 1830, 940, 5, '#465f66');
  box(70, 1830, 940 * Math.max(0, Math.min(1, seconds / timeline.duration)), 5, '#d2a864');
};
window.renderFrame(0);
window.ready = true;
