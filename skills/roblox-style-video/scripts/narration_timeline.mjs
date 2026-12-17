#!/usr/bin/env node
/**
 * Validate and load the provider-neutral, user-supplied narration timeline.
 */

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const TIMING_SOURCES = new Set(["provider", "synthesized-clips", "forced-alignment", "asr", "sentence-segmentation", "manual"]);
const INFERRED_TIMING_SOURCES = new Set(["forced-alignment", "asr", "sentence-segmentation"]);
const DURATION_TOLERANCE_SEC = 0.1;

export function validateNarrationTimeline(timeline, audioDuration) {
  if (!timeline || typeof timeline !== "object" || Array.isArray(timeline)) {
    throw new Error("Narration timeline must be a JSON object.");
  }
  if (timeline.version !== "1.0") {
    throw new Error(`Unsupported narration timeline version: ${timeline.version || "(missing)"}`);
  }
  if (!Number.isFinite(audioDuration) || audioDuration <= 0) {
    throw new Error("Narration audio duration must be a positive finite number.");
  }
  const declaredDuration = Number(timeline.duration);
  if (!Number.isFinite(declaredDuration) || declaredDuration <= 0) {
    throw new Error("Narration timeline duration must be a positive finite number.");
  }
  if (Math.abs(declaredDuration - audioDuration) > DURATION_TOLERANCE_SEC) {
    throw new Error(
      `Narration timeline duration (${declaredDuration.toFixed(3)}s) differs from audio duration ` +
        `(${audioDuration.toFixed(3)}s) by more than ${DURATION_TOLERANCE_SEC.toFixed(1)}s. ` +
        `Set narration.trimToTimeline=true to intentionally use only the first ${declaredDuration.toFixed(3)} seconds, ` +
        "or update the timeline duration and segment timestamps to match the recording."
    );
  }
  if (!TIMING_SOURCES.has(timeline.timingSource)) {
    throw new Error(`Narration timeline timingSource must be one of: ${[...TIMING_SOURCES].join(", ")}.`);
  }
  if (!Array.isArray(timeline.segments) || timeline.segments.length === 0) {
    throw new Error("Narration timeline must contain at least one segment.");
  }

  let previousEnd = 0;
  for (const [index, segment] of timeline.segments.entries()) {
    const label = `Narration segment ${segment && segment.id ? `"${segment.id}"` : index + 1}`;
    if (!segment || typeof segment !== "object" || Array.isArray(segment)) {
      throw new Error(`${label} must be an object.`);
    }
    if (segment.type !== "narration") {
      throw new Error(`${label} must have type "narration".`);
    }
    if (typeof segment.text !== "string" || !segment.text.trim()) {
      throw new Error(`${label} must have non-empty text.`);
    }
    if (segment.emphasis !== undefined && (!Array.isArray(segment.emphasis) || segment.emphasis.some((term) => typeof term !== "string" || !term.trim()))) {
      throw new Error(`${label} emphasis must be an array of non-empty strings when provided.`);
    }
    const start = Number(segment.start);
    const end = Number(segment.end);
    if (!Number.isFinite(start) || !Number.isFinite(end) || start < 0 || end <= start || end > audioDuration + 1e-6) {
      throw new Error(`${label} must have finite start/end times within the narration audio.`);
    }
    if (start < previousEnd - 1e-6) {
      throw new Error(`${label} overlaps or is out of order; narration segments must not overlap.`);
    }
    if (INFERRED_TIMING_SOURCES.has(timeline.timingSource)) {
      const confidence = Number(segment.confidence);
      if (!Number.isFinite(confidence) || confidence < 0 || confidence > 1) {
        throw new Error(`${label} needs a confidence value from 0 to 1 for ${timeline.timingSource} timing.`);
      }
    }
    if (segment.words !== undefined) {
      if (!Array.isArray(segment.words)) throw new Error(`${label} words must be an array when provided.`);
      let wordEnd = start;
      for (const [wordIndex, word] of segment.words.entries()) {
        const wordLabel = `${label}, word ${wordIndex + 1}`;
        const wordStart = Number(word && word.start);
        const wordFinish = Number(word && word.end);
        if (
          !word ||
          typeof word.text !== "string" ||
          !word.text.trim() ||
          !Number.isFinite(wordStart) ||
          !Number.isFinite(wordFinish) ||
          wordStart < start ||
          wordFinish <= wordStart ||
          wordFinish > end ||
          wordStart < wordEnd - 1e-6
        ) {
          throw new Error(`${wordLabel} must have ordered, finite timestamps within its segment and non-empty text.`);
        }
        wordEnd = wordFinish;
      }
    }
    previousEnd = end;
  }
  return { ...timeline, duration: audioDuration };
}

function probeAudioDuration(audioPath) {
  let result;
  try {
    result = execFileSync(
      "ffprobe",
      ["-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_type,duration:format=duration", "-of", "json", audioPath],
      { encoding: "utf8" }
    );
  } catch (error) {
    throw new Error(`Could not probe narration audio "${audioPath}" with ffprobe: ${error.message}`);
  }
  let media;
  try {
    media = JSON.parse(result);
  } catch (error) {
    throw new Error(`Could not parse ffprobe output for narration audio "${audioPath}": ${error.message}`);
  }
  if (!Array.isArray(media.streams) || !media.streams.some((stream) => stream.codec_type === "audio")) {
    throw new Error(`Narration audio "${audioPath}" does not contain an audio stream.`);
  }
  const streamDuration = Number(media.streams.find((stream) => stream.codec_type === "audio")?.duration);
  const duration = streamDuration || Number(media.format?.duration);
  if (!Number.isFinite(duration) || duration <= 0) {
    throw new Error(`Narration audio "${audioPath}" has no valid duration.`);
  }
  return duration;
}

function directScenes(shots, timeline, pacing) {
  const targets = { fast: 1.6, balanced: 2.6, cinematic: 4 };
  if (!Object.hasOwn(targets, pacing)) throw new Error("Expected narration.pacing: fast, balanced or cinematic.");
  const scenes = new Map();
  for (const shot of shots || []) {
    if (!shot.id || scenes.has(shot.id)) throw new Error("Narration pacing requires unique shot ids.");
    scenes.set(shot.id, shot);
  }
  return timeline.segments.flatMap((segment, i, segments) => {
    const shot = scenes.get(segment.sceneId);
    if (!shot) throw new Error(`Unknown narration sceneId: ${segment.sceneId}`);
    const start = i === 0 ? 0 : Number(segment.start);
    const duration = Number(segments[i + 1]?.start ?? timeline.duration) - start;
    if (duration < 0.2 - 1e-6) throw new Error(`Scene ${shot.id} needs at least 0.2 seconds.`);
    const primary = { ...shot, durationSec: duration };
    // Only punch in on a held, emphasized beat. Never replay dialogue or one-shot cues.
    if (!segment.emphasis?.length || duration < targets[pacing] * 1.5 || !shot.camera?.subject ||
        shot.dialogue?.length || shot.chatEn || shot.titleCard || shot.sfx || shot.sfxCue || shot.music) return [primary];
    const cut = duration * 0.6;
    const size = ["cu", "mcu", "ecu"].includes(shot.camera.size) ? "ms" : "mcu";
    return [
      { ...primary, durationSec: cut },
      { ...primary, id: `${shot.id}_reaction_${i + 1}`, durationSec: duration - cut,
        camera: { ...shot.camera, size, move: "push_in" }, transitionIn: "cut" }
    ];
  });
}

function directVisualEvents(shots, timeline, events) {
  if (!Array.isArray(events) || events.length === 0) {
    throw new Error("narration.visualEvents must be a non-empty array.");
  }
  const shotsById = new Map();
  for (const shot of shots || []) {
    if (!shot.id || shotsById.has(shot.id)) throw new Error("Narration visual events require unique shot ids.");
    shotsById.set(shot.id, shot);
  }
  const used = new Set();
  return events.map((event, i) => {
    if (!event || typeof event !== "object" || Array.isArray(event) ||
        typeof event.shotId !== "string" || !event.shotId.trim() ||
        typeof event.start !== "number" || !Number.isFinite(event.start)) {
      throw new Error(`Narration visual event ${i + 1} needs a shotId and a finite numeric start.`);
    }
    if (i === 0 && event.start !== 0) throw new Error("The first narration visual event must start at 0.");
    if (used.has(event.shotId)) throw new Error(`Narration visual event repeats shotId: ${event.shotId}`);
    const shot = shotsById.get(event.shotId);
    if (!shot) throw new Error(`Unknown narration visual event shotId: ${event.shotId}`);
    const end = i + 1 < events.length ? events[i + 1]?.start : timeline.duration;
    if (typeof end !== "number" || !Number.isFinite(end) || event.start < 0 ||
        end > timeline.duration || end - event.start < 0.2 - 1e-6) {
      throw new Error(`Narration visual event ${i + 1} must be ordered and last at least 0.2 seconds within the audio.`);
    }
    used.add(event.shotId);
    return { ...shot, durationSec: end - event.start };
  });
}

export function loadNarrationProject(spec, baseDir = process.cwd(), options = {}) {
  const config = spec && spec.narration;
  if (config === undefined) return spec;
  if (!config || typeof config !== "object" || Array.isArray(config)) {
    throw new Error("Narration configuration must be an object.");
  }
  if (config.enabled !== true && config.enabled !== false) {
    throw new Error("Narration configuration needs an explicit enabled boolean.");
  }
  if (config.enabled === false) return spec;

  if (typeof config.timeline !== "string" || !config.timeline.trim()) {
    throw new Error('Narration is enabled but narration.timeline is missing; generate audio and a timeline with scripts/generate_narration.py, or provide an existing timeline JSON file.');
  }
  const timelinePath = path.resolve(baseDir, config.timeline);
  if (!fs.existsSync(timelinePath)) {
    throw new Error(`Narration timeline not found: ${timelinePath}`);
  }
  let timeline;
  try {
    timeline = JSON.parse(fs.readFileSync(timelinePath, "utf8").replace(/^\uFEFF/, ""));
  } catch (error) {
    throw new Error(`Could not read narration timeline "${timelinePath}": ${error.message}`);
  }

  const configuredAudio = typeof config.audio === "string" ? config.audio.trim() : "";
  const timelineAudio = timeline && timeline.audio && typeof timeline.audio.path === "string" ? timeline.audio.path.trim() : "";
  const audioPath = path.resolve(baseDir, configuredAudio || timelineAudio);
  if (!configuredAudio && !timelineAudio) {
    throw new Error("Narration is enabled but no narration.audio path was provided.");
  }
  if (!fs.existsSync(audioPath)) {
    throw new Error(`Narration audio not found: ${audioPath}`);
  }
  const mediaDuration = (options.probeAudioDuration || probeAudioDuration)(audioPath);
  let audioDuration = mediaDuration;
  if (config.trimToTimeline === true) {
    const timelineDuration = Number(timeline.duration);
    if (!Number.isFinite(timelineDuration) || timelineDuration <= 0) {
      throw new Error("Narration timeline duration must be positive to trim audio to the timeline.");
    }
    if (timelineDuration > mediaDuration + DURATION_TOLERANCE_SEC) {
      throw new Error(
        `Cannot trim narration audio (${mediaDuration.toFixed(3)}s) to the longer timeline ` +
          `(${timelineDuration.toFixed(3)}s).`
      );
    }
    audioDuration = timelineDuration;
  }
  const validated = validateNarrationTimeline(timeline, audioDuration);
  const audio = { ...(validated.audio || {}), path: audioPath };
  if (config.voice) audio.voice = config.voice;
  if (config.language) audio.language = config.language;

  const { clipSecPerShot: _ignoredClipSecPerShot, ...baseSpec } = spec;
  if (config.visualEvents !== undefined) {
    if (config.pacing !== undefined) throw new Error("Use narration.visualEvents or narration.pacing, not both.");
    baseSpec.shots = directVisualEvents(spec.shots, validated, config.visualEvents);
  } else if (config.pacing !== undefined) {
    baseSpec.shots = directScenes(spec.shots, validated, config.pacing);
  }
  return {
    ...baseSpec,
    durationSeconds: audioDuration,
    _narrationTimeline: { ...validated, audio }
  };
}
