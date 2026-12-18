import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const dir = path.dirname(fileURLToPath(import.meta.url));
const timeline = JSON.parse(fs.readFileSync(path.join(dir, "narration-take", "narration.timeline.json"), "utf8"));
const positions = [0, 14.4, 28.8, 68.4, 79.2, 97.2, 118.8];
if (timeline.segments.length !== positions.length) throw new Error("Unexpected narration segment count");
const lines = [
  "[0:v]trim=end=97.2,setpts=PTS-STARTPTS[first]",
  "[1:v]trim=end=25.2,setpts=PTS-STARTPTS[last]",
  "[first][last]concat=n=2:v=1:a=0[video]",
  `[2:a]asplit=${positions.length}${positions.map((_, i) => `[src${i}]`).join("")}`
];
timeline.segments.forEach((segment, i) => {
  const delay = Math.round(positions[i] * 1000);
  lines.push(`[src${i}]atrim=start=${segment.start}:end=${segment.end},asetpts=PTS-STARTPTS,adelay=${delay}:all=1[phrase${i}]`);
});
lines.push(
  `${positions.map((_, i) => `[phrase${i}]`).join("")}amix=inputs=${positions.length}:duration=longest:normalize=0,volume=0.7,apad=whole_dur=122.4,asplit=2[voice][sidechain]`,
  "[0:a]atrim=end=122.4,asetpts=PTS-STARTPTS,volume=0.65[music]",
  "[music][sidechain]sidechaincompress=threshold=0.025:ratio=6:attack=20:release=350[ducked]",
  "[ducked][voice]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.93[audio]"
);
const args = [
  "-hide_banner", "-loglevel", "error", "-y",
  "-i", path.join(dir, "video", "worlds_of_light.mp4"),
  "-i", path.join(dir, "sets-video", "worlds_of_light_sets.mp4"),
  "-i", path.join(dir, "narration-take", "narration.wav"),
  "-filter_complex", lines.join(";"),
  "-map", "[video]", "-map", "[audio]",
  "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
  "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
  path.join(dir, "worlds_of_light_final.mp4")
];
execFileSync("ffmpeg", args, { stdio: "inherit" });
