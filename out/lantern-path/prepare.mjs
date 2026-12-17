import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const dir = path.dirname(fileURLToPath(import.meta.url));
const lines = [
  "At dusk, Mia and Kai met in the village.",
  "Mia hurried along the forest path.",
  "There, she spotted a lantern.",
  "She picked it up and ran back home.",
  "Together again, the friends admired the little lantern."
];
const pauses = [0.5, 0.6, 0.6, 0.7, 1];
const inputs = lines.map((_, i) => path.join(dir, `voice-${i}.wav`));
const audio = path.join(dir, "narration.wav");
const probe = (file) => Number(execFileSync("ffprobe", [
  "-v", "error", "-show_entries", "format=duration",
  "-of", "default=noprint_wrappers=1:nokey=1", file
], { encoding: "utf8" }).trim());
const durations = inputs.map(probe);
if (durations.some((n) => !Number.isFinite(n) || n <= 0)) throw new Error("Invalid narration phrase duration.");
const filters = inputs.map((_, i) => `[${i}:a]apad=pad_dur=${pauses[i]}[a${i}]`);
filters.push(`${inputs.map((_, i) => `[a${i}]`).join("")}concat=n=${inputs.length}:v=0:a=1[out]`);
execFileSync("ffmpeg", [
  "-hide_banner", "-loglevel", "error", "-y",
  ...inputs.flatMap((f) => ["-i", f]), "-filter_complex", filters.join(";"),
  "-map", "[out]", "-c:a", "pcm_s16le", audio
], { stdio: "inherit" });

const round = (n) => Number(n.toFixed(6));
let cursor = 0;
const segments = lines.map((text, i) => {
  const start = cursor;
  const end = start + durations[i];
  cursor = end + pauses[i];
  return { id: `phrase_${i + 1}`, type: "narration", text, start: round(start), end: round(end) };
});
const duration = probe(audio);
const timeline = { version: "1.0", duration, timingSource: "manual", audio: { path: "narration.wav" }, segments };
fs.writeFileSync(path.join(dir, "narration.timeline.json"), `${JSON.stringify(timeline, null, 2)}\n`);

const episodeFile = path.join(dir, "episode.json");
const spec = JSON.parse(fs.readFileSync(episodeFile, "utf8"));
for (const shot of [spec.shots[0], spec.shots[1], ...spec.shots.slice(8)]) {
  const kai = shot.actors.find((actor) => actor.castId === "kai");
  if (!kai) throw new Error(`Kai is absent from ${shot.id}.`);
  kai.pos = [-1.25, 0, 0];
  kai.yaw = 0.42;
}
spec.shots[0].actors.find((actor) => actor.castId === "mia").pos = [0.15, 0, 0.08];
spec.shots[0].actors.find((actor) => actor.castId === "mia").yaw = -0.42;
spec.shots[1].actors.find((actor) => actor.castId === "mia").fromPos = [0.15, 0, 0.08];
spec.shots[8].actors.find((actor) => actor.castId === "mia").toPos = [0.15, 0, 0.08];
for (const shot of spec.shots.slice(9)) {
  const mia = shot.actors.find((actor) => actor.castId === "mia");
  mia.pos = [0.15, 0, 0.08];
  mia.yaw = -0.42;
}
const shotStarts = [
  0, segments[0].start + (durations[0] + pauses[0]) * 0.54,
  segments[1].start, segments[1].start + (durations[1] + pauses[1]) * 0.52,
  segments[2].start, segments[2].start + (durations[2] + pauses[2]) * 0.55,
  segments[3].start, segments[3].start + (durations[3] + pauses[3]) * 0.50,
  segments[4].start, segments[4].start + (duration - segments[4].start) * 0.38,
  segments[4].start + (duration - segments[4].start) * 0.65
];
if (spec.shots.length !== shotStarts.length) throw new Error("Unexpected director shot count.");
for (const shot of spec.shots.slice(8)) {
  const mia = shot.actors.find((actor) => actor.castId === "mia");
  if (!mia) throw new Error(`Mia is absent from ${shot.id}.`);
  mia.handPropR = "lantern";
  mia.interaction = { hand: "right", propId: "lantern", intent: "hold", contact: "grip", visibility: "camera-facing" };
}
const reaction = spec.shots[5].actors.find((actor) => actor.castId === "mia");
reaction.gaze = { targetId: "lantern" };
spec.shots[10].camera.subject = ["mia", "kai"];
spec.captions = "en";
spec.narration = {
  enabled: true, audio: "narration.wav", timeline: "narration.timeline.json", language: "en",
  voice: "Microsoft Zira Desktop",
  visualEvents: spec.shots.map((shot, i) => ({ shotId: shot.id, start: round(shotStarts[i]) }))
};
fs.writeFileSync(episodeFile, `${JSON.stringify(spec, null, 2)}\n`);
const rows = spec.shots.map((shot, i) => {
  const end = i + 1 < shotStarts.length ? shotStarts[i + 1] : duration;
  return `| ${shot.id} | ${shotStarts[i].toFixed(2)}–${end.toFixed(2)} | ${shot.backdrop} | ${shot.beat} | ${shot.camera.size} / ${shot.camera.move} |`;
});
fs.writeFileSync(path.join(dir, "visual-shotlist.md"), [
  "# The Lantern Path — visual edit",
  "",
  "Mia leaves her friend Kai in the village, finds a lantern on a forest path, and carries it back to him.",
  "",
  "| Shot | Time (s) | Location | Beat | Camera |",
  "| --- | --- | --- | --- | --- |",
  ...rows, "",
  "Narration phrases and visual cuts are timed independently; travel between locations is an authored edit.",
  ""
].join("\n"));
console.log(`Prepared ${spec.shots.length} visual events over ${duration.toFixed(2)} seconds.`);
