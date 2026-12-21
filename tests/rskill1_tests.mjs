import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const pipeline = path.join(root, "pipelines", "rskill1", "pipeline.mjs");
const hasFfmpeg = ["ffmpeg", "ffprobe"].every((tool) => spawnSync(tool, ["-version"]).status === 0);

function command(...args) {
  return spawnSync(process.execPath, [pipeline, ...args], { cwd: root, encoding: "utf8" });
}

test("rskill1 plans into an isolated take and refuses to overwrite it", (t) => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "rskill1-"));
  t.after(() => fs.rmSync(tmp, { recursive: true, force: true }));
  const input = path.join(root, "templates", "screenplay_template.txt");
  const args = ["plan", "--script", input, "--name", "take-1", "--workspace", tmp];
  const result = command(...args);
  assert.equal(result.status, 0, result.stderr);
  assert.ok(fs.existsSync(path.join(tmp, "take-1", "episode.json")));
  assert.ok(fs.existsSync(path.join(tmp, "take-1", "shotlist.md")));
  assert.notEqual(command(...args).status, 0);
  assert.notEqual(command("plan", "--script", input, "--name", "../escape", "--workspace", tmp).status, 0);
});

test("rskill1 validates real narration inputs before rendering", { skip: !hasFfmpeg }, (t) => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "rskill1-"));
  t.after(() => fs.rmSync(tmp, { recursive: true, force: true }));
  const audio = path.join(tmp, "voice.wav");
  const generated = spawnSync("ffmpeg", [
    "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
    "-t", "1", audio
  ]);
  assert.equal(generated.status, 0);
  const timeline = {
    version: "1.0", duration: 1, timingSource: "manual",
    segments: [{ id: "one", type: "narration", text: "A story.", start: 0, end: 1 }]
  };
  fs.writeFileSync(path.join(tmp, "timeline.json"), JSON.stringify(timeline));
  const spec = {
    shots: [{ id: "one", durationSec: 1 }],
    narration: { enabled: true, audio: "voice.wav", timeline: "timeline.json" }
  };
  const specPath = path.join(tmp, "episode.json");
  fs.writeFileSync(specPath, JSON.stringify(spec));
  assert.equal(command("check", "--spec", specPath).status, 0);

  timeline.segments[0].end = 2;
  fs.writeFileSync(path.join(tmp, "timeline.json"), JSON.stringify(timeline));
  const invalid = command("render", "--spec", specPath, "--name", "bad", "--stage", "first-place", "--workspace", tmp);
  assert.notEqual(invalid.status, 0);
  assert.match(invalid.stderr, /within the narration audio/);
  assert.equal(fs.existsSync(path.join(tmp, "bad")), false);
  spec.narration.enabled = false;
  fs.writeFileSync(specPath, JSON.stringify(spec));
  assert.match(command("check", "--spec", specPath).stderr, /narration.enabled/);
});
