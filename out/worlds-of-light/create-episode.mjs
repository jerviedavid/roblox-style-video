import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { CAST_LIBRARY, CAST_LIBRARY_IDS } from "../../scripts/cast_library.mjs";
import { BACKDROPS } from "../../scripts/director.mjs";

const dir = path.dirname(fileURLToPath(import.meta.url));
const classics = ["noob", "guest", "bacon", "builderman", "obby", "y2k", "chef", "base-gray", "police", "zombie", "clerk", "commuter", "theo"];
const themes = [...classics, ...CAST_LIBRARY_IDS];
const locations = [...BACKDROPS, "suburban_house", "cozy_cafe", "park", "forest", "city_street", "bedroom", "classroom"];
const beats = [
  "The festival light is fading. Noob races aboard!",
  "At the plaza, friends send Noob toward the first clue.",
  "A shop team points toward the missing power.",
  "The search continues between the shelves.",
  "At the neon tower, the spark flickers again.",
  "A sleepy room hides the next direction.",
  "Across the sky course, the tiny spark hangs on.",
  "The plaza crew cheers Noob onward.",
  "A cafe team spots a glimmer in the distance.",
  "On the runway, everyone joins the search.",
  "In the kitchen, the spark begins to dim.",
  "From the watchtower: a light beyond the bridge!",
  "The street team clears a path for Noob.",
  "Even the dark hallway cannot stop the crew.",
  "The lava bridge is the hardest crossing yet.",
  "At school, new friends solve the final clue.",
  "The sand court erupts with encouragement.",
  "At the studio, the spark nearly goes out.",
  "A house full of friends keeps hope alive.",
  "The cafe team shares one more bright idea.",
  "In the park, Noob finds the way forward.",
  "The forest friends reveal the hidden path.",
  "The city rallies behind the little spark.",
  "Back in the bedroom, the light grows stronger.",
  "Together at school, everyone saves the festival!"
];
if (themes.length !== 68 || locations.length !== beats.length) throw new Error("Unexpected cast or location inventory");
const names = Object.fromEntries(themes.map((id) => [id, CAST_LIBRARY[id]?.nameEn || id.replaceAll("-", " ").replace(/\b\w/g, (c) => c.toUpperCase())]));
const sequence = locations.flatMap((location, i) => i < 9 ? [i, i] : [i]);
const groups = Array.from({ length: sequence.length }, (_, i) => themes.slice(1 + i * 2, 1 + (i + 1) * 2));
const shots = sequence.map((locationIndex, i) => {
  const location = locations[locationIndex];
  const group = groups[i];
  const cast = [group[0], "noob", ...group.slice(1)];
  return {
    id: `shot_${String(i + 1).padStart(2, "0")}`,
    backdrop: locationIndex < BACKDROPS.length ? location : "kit_stage",
    ...(locationIndex >= BACKDROPS.length ? { environment: location } : {}),
    durationSec: 3.6,
    role: location.replaceAll("_", " "),
    camera: { size: "ws", subject: cast, move: i % 2 ? "truck_right" : "push_in", intensity: 0.3 },
    actors: cast.map((id, j) => ({
      castId: id,
      pos: [(j - (cast.length - 1) / 2) * 1.05, 0, 0],
      yaw: 0,
      pose: locationIndex === 24 ? "dance" : id === "noob" ? "walk" : "shrug",
      ...(id === "noob" ? { handPropR: "spark" } : {})
    })),
    titleCard: { en: beats[locationIndex], sec: 3.5, position: "top" },
    actionEn: beats[locationIndex]
  };
});
const spec = {
  slug: "worlds_of_light",
  titleEn: "Worlds of Light",
  titleZh: "Worlds of Light",
  tone: "adventure",
  captions: "en",
  fps: 24,
  rig: "r6",
  environmentSeed: "worlds-of-light",
  audio: { mood: "upbeat" },
  cast: themes.map((id) => ({ id, name: names[id], theme3d: id, face: CAST_LIBRARY[id]?.face || "smile" })),
  assets: {
    spark: {
      description: "A glowing golden festival light",
      parts: [{ shape: "sphere", size: [0.19], color: "#ffe36e", material: "glow" }]
    }
  },
  backdrops: Object.fromEntries(BACKDROPS.map((id) => [id, { base: id }])),
  shots
};
fs.writeFileSync(path.join(dir, "episode.json"), `${JSON.stringify(spec, null, 2)}\n`);
const rows = shots.map((shot, i) => `| ${i + 1} | ${shot.role} | ${shot.actors.map((a) => names[a.castId]).join(", ")} | ${shot.actionEn} |`);
fs.writeFileSync(path.join(dir, "story.md"), `# Worlds of Light\n\nNoob carries the fading festival spark across connected worlds. Friends in each place help keep the search alive until the light shines again.\n\n| Shot | Location | Cast | Story |\n| --- | --- | --- | --- |\n${rows.join("\n")}\n`);
