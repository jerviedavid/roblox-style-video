import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { loadNarrationProject } from "../../scripts/narration_timeline.mjs";

const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), "chipmunk-take");
const episodeFile = path.join(dir, "episode.json");
const spec = JSON.parse(fs.readFileSync(episodeFile, "utf8"));
const timeline = JSON.parse(fs.readFileSync(path.join(dir, "narration.timeline.json"), "utf8"));
if (timeline.segments.length !== 5 || spec.shots.length !== 11) throw new Error("Unexpected narration or shot count.");
const segments = timeline.segments;
const boundary = (i) => i + 1 < segments.length ? segments[i + 1].start : timeline.duration;
const middle = (i, fraction) => segments[i].start + (boundary(i) - segments[i].start) * fraction;
const starts = [
  0, middle(0, 0.54), segments[1].start, middle(1, 0.52),
  segments[2].start, middle(2, 0.55), segments[3].start, middle(3, 0.50),
  segments[4].start, middle(4, 0.38), middle(4, 0.65)
];
spec.narration.visualEvents = spec.shots.map((shot, i) => ({ shotId: shot.id, start: Number(starts[i].toFixed(6)) }));
loadNarrationProject(spec, dir);
fs.writeFileSync(episodeFile, `${JSON.stringify(spec, null, 2)}\n`);
const rows = spec.shots.map((shot, i) => {
  const end = i + 1 < starts.length ? starts[i + 1] : timeline.duration;
  return `| ${shot.id} | ${starts[i].toFixed(2)}–${end.toFixed(2)} | ${shot.backdrop} | ${shot.beat} | ${shot.camera.size} / ${shot.camera.move} |`;
});
fs.writeFileSync(path.join(dir, "visual-shotlist.md"), [
  "# The Lantern Path — chipmunk narration edit", "",
  "Mia leaves her friend Kai in the village, finds a lantern on a forest path, and carries it back to him.", "",
  "| Shot | Time (s) | Location | Beat | Camera |",
  "| --- | --- | --- | --- | --- |", ...rows, "",
  "Narration phrases and visual cuts are timed independently; travel between locations is an authored edit.", ""
].join("\n"));
console.log(`Validated ${starts.length} shots against ${timeline.duration.toFixed(2)} seconds of narration.`);
