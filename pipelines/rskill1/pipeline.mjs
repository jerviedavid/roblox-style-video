#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { loadNarrationProject } from "../../scripts/narration_timeline.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const DEFAULT_WORKSPACE = path.join(ROOT, "pipelines", "rskill1", "workspace");
const usage = `Usage:
  node pipelines/rskill1/pipeline.mjs plan --script <screenplay.txt> --name <take>
  node pipelines/rskill1/pipeline.mjs plan --story <story.json> --name <take>
  node pipelines/rskill1/pipeline.mjs check --spec <episode.json>
  node pipelines/rskill1/pipeline.mjs render --spec <episode.json> --name <take> --stage <first-place|full> [--quality draft|standard|high|ultra]

All commands accept --workspace <directory>. A first-place render needs a
separately authored first-place episode and matching narration timeline.`;

function run(program, args) {
  execFileSync(program, args, { stdio: "inherit", cwd: ROOT });
}

function checkSpec(specPath) {
  if (!specPath) throw new Error("--spec is required.");
  const file = path.resolve(specPath);
  const spec = JSON.parse(fs.readFileSync(file, "utf8").replace(/^\uFEFF/, ""));
  if (!Array.isArray(spec.shots) || spec.shots.length === 0) {
    throw new Error("Episode must contain a non-empty shots array.");
  }
  if (spec.narration?.enabled !== true) {
    throw new Error("Episode must have narration.enabled set to true and a recording and timeline.");
  }
  const loaded = loadNarrationProject(spec, path.dirname(file));
  for (const program of ["ffmpeg", "ffprobe"]) {
    try {
      execFileSync(program, ["-version"], { stdio: "ignore" });
    } catch (error) {
      throw new Error(`Could not run ${program}: ${error.message}`);
    }
  }
  console.log(`Validated ${loaded.shots.length} shots and ${loaded.durationSeconds.toFixed(2)} seconds of narration.`);
  return file;
}

function takePath(workspace, name) {
  if (!name || !/^[a-zA-Z0-9][a-zA-Z0-9_-]*$/.test(name)) {
    throw new Error("--name must contain only letters, numbers, underscores, or hyphens.");
  }
  return path.join(workspace, name);
}

try {
  const [command, ...args] = process.argv.slice(2);
  if (!command || command === "--help" || command === "-h") {
    console.log(usage);
    process.exit(command ? 0 : 1);
  }
  const { values } = parseArgs({
    args,
    options: {
      script: { type: "string" },
      story: { type: "string" },
      name: { type: "string" },
      spec: { type: "string" },
      stage: { type: "string" },
      quality: { type: "string" },
      workspace: { type: "string" }
    }
  });
  const workspace = path.resolve(values.workspace || DEFAULT_WORKSPACE);
  if (command === "plan") {
    if (Boolean(values.script) === Boolean(values.story)) throw new Error("Supply exactly one of --script or --story.");
    const take = takePath(workspace, values.name);
    fs.mkdirSync(workspace, { recursive: true });
    fs.mkdirSync(take);
    const inputFlag = values.script ? "--script" : "--story";
    run(process.execPath, [
      path.join(ROOT, "scripts", "director.mjs"), inputFlag, path.resolve(values.script || values.story),
      "--out", path.join(take, "episode.json"), "--notes", path.join(take, "shotlist.md"), "--lang", "en"
    ]);
  } else if (command === "check") {
    checkSpec(values.spec);
  } else if (command === "render") {
    if (!["first-place", "full"].includes(values.stage)) throw new Error("--stage must be first-place or full.");
    if (values.quality && !["draft", "standard", "high", "ultra"].includes(values.quality)) {
      throw new Error("--quality must be draft, standard, high, or ultra.");
    }
    const take = takePath(workspace, values.name);
    const spec = checkSpec(values.spec);
    fs.mkdirSync(take, { recursive: true });
    const output = path.join(take, values.stage);
    fs.mkdirSync(output);
    const renderArgs = [
      path.join(ROOT, "scripts", "render_preview.mjs"), "--spec", spec, "--out-dir", output,
      "--quality", values.quality || "draft"
    ];
    run(process.execPath, renderArgs);
  } else {
    throw new Error(`Unknown command: ${command}`);
  }
} catch (error) {
  console.error(`ERROR: ${error.message}`);
  process.exitCode = 1;
}
