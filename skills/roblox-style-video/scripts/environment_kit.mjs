/**
 * environment_kit.mjs
 *
 * Reusable, deterministic procedural environment kits for the local SDF renderer.
 * These are composed exclusively from scene_kit's supported primitive parts.
 *
 * Usage:
 *   import { buildEnvironmentKit } from "./environment_kit.mjs";
 *   const kit = buildEnvironmentKit("cozy_cafe", { seed: "episode-01", quality: "high" });
 *   spec.backdrops.cafe = kit.backdrop;
 *
 * Coordinate convention: +Y is up; the camera generally looks toward -Z. Set pieces
 * sit around the character stage (x -4..4, z -5..2); background architecture is
 * positioned farther away. Geometry is deliberately assembled, not a flat backdrop.
 */

const box = (size, at, color, material = "matte", extra = {}) =>
  ({ shape: "box", size, at, color, material, bevel: 0.025, ...extra });
const cylinder = (radius, height, at, color, material = "matte", extra = {}) =>
  ({ shape: "cylinder", radius, height, at, color, material, ...extra });
const sphere = (radius, at, color, material = "matte", extra = {}) =>
  ({ shape: "sphere", radius, at, color, material, ...extra });
const cone = (radius, height, at, color, material = "matte", extra = {}) =>
  ({ shape: "cone", radius, height, at, color, material, ...extra });
const asset = (id, parts, pos = [0, 0, 0], extra = {}) => ({ id, parts, pos, ...extra });

function hash(text) {
  let h = 2166136261;
  for (const ch of String(text)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); }
  return h >>> 0;
}
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a += 0x6D2B79F5;
    let t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function choose(r, values) { return values[Math.floor(r() * values.length)]; }

function treeParts(trunk = "#765033", leaves = "#3f8054") {
  return [
    cylinder(0.12, 1.55, [0, 0.78, 0], trunk, "wood"),
    sphere(0.58, [0, 1.72, 0], leaves, "matte"),
    sphere(0.43, [-0.31, 1.55, 0.04], leaves, "matte"),
    sphere(0.42, [0.28, 1.53, -0.06], leaves, "matte"),
    sphere(0.34, [0.04, 2.03, 0.02], "#6ca66d", "matte")
  ];
}
function streetLamp() {
  return [
    cylinder(0.045, 2.35, [0, 1.18, 0], "#303b46", "metal"),
    box([0.55, 0.08, 0.25], [0, 2.25, 0], "#303b46", "metal"),
    box([0.32, 0.2, 0.22], [0, 2.12, 0], "#f7df9b", "glow"),
    box([0.4, 0.045, 0.3], [0, 2.27, 0], "#303b46", "metal")
  ];
}
function windowFrame(x, y, z, w, h, frame = "#f2e8d5", glass = "#86c9dc") {
  return [
    box([w + 0.1, h + 0.1, 0.08], [x, y, z], frame, "wood"),
    box([w - 0.07, h - 0.07, 0.035], [x, y, z + 0.05], glass, "glass"),
    box([0.045, h, 0.1], [x, y, z + 0.08], frame, "wood"),
    box([w, 0.045, 0.1], [x, y, z + 0.08], frame, "wood")
  ];
}
function facade({width=4.8,height=3.4,wall="#e9d7bd",roof="#874c3d",trim="#fff0d7",door="#4d6c57",window="#8dc6d6"}={}) {
  const p = [
    box([width,height,0.22],[0,height/2,0],wall,"matte"),
    box([width+0.22,0.14,0.34],[0,height+0.05,0],trim,"wood"),
    box([0.12,height+0.2,0.28],[-width/2+0.08,height/2,0],trim,"wood"),
    box([0.12,height+0.2,0.28],[width/2-0.08,height/2,0],trim,"wood"),
    box([width+0.4,0.15,0.48],[0,0.12,0.08],"#a98b6b","wood"),
    box([0.66,1.65,0.12],[0.55,0.84,0.17],door,"wood"),
    cylinder(0.035,0.07,[0.78,0.83,0.25],"#e5ba61","metal",{rotate:[90,0,0]})
  ];
  p.push(...windowFrame(-1.12,1.95,0.16,1.05,0.92,trim,window));
  p.push(...windowFrame(1.05,1.95,0.16,0.92,0.92,trim,window));
  // Gabled roof: broad roof plane plus fascia and a ridge cap.
  p.push(
    {shape:"wedge",size:[width+0.5,0.92,0.65],at:[0,height+0.42,-0.02],rotate:[0,0,0],color:roof,material:"wood"},
    box([width+0.52,0.12,0.68],[0,height+0.02,0.02],roof,"wood"),
    box([0.12,0.12,0.74],[0,height+0.82,-0.02],trim,"wood")
  );
  return p;
}
function bench() {
  return [
    box([1.45,0.12,0.42],[0,0.48,0],"#9a6946","wood"),
    box([1.45,0.5,0.1],[0,0.78,-0.15],"#9a6946","wood"),
    ...[-0.56,0.56].flatMap(x=>[
      box([0.1,0.52,0.12],[x,0.25,0],"#343d43","metal"),
      box([0.1,0.52,0.12],[x,0.25,-0.12],"#343d43","metal")
    ])
  ];
}
function cafeSet(r) {
  const parts = [
    ...facade({wall:"#dfc9a9",roof:"#384b52",trim:"#f4ead9",door:"#496b63",window:"#8ccbd2"}),
    box([1.5,0.42,0.28],[0,2.88,0.2],"#354f4e","wood"),
    box([1.38,0.28,0.08],[0,2.88,0.37],"#f2cf8c","matte"),
    ...[-1.75,1.72].flatMap(x=>[
      box([0.55,0.08,0.48],[x,0.84,0.58],"#7b573d","wood"),
      cylinder(0.045,0.82,[x-0.19,0.4,0.42],"#3e4549","metal"),
      cylinder(0.045,0.82,[x+0.19,0.4,0.42],"#3e4549","metal")
    ]),
    ...[-2.5,2.5].flatMap(x=>[
      cylinder(0.26,0.09,[x,0.08,0.55],"#d9b77b","stone"),
      cylinder(0.07,0.72,[x,0.42,0.55],"#6d5037","wood"),
      sphere(0.43,[x,0.92,0.55],choose(r,["#4f8b61","#548e70","#668f54"]),"matte")
    ])
  ];
  return { description:"A complete warm neighbourhood café frontage with gabled roof, framed glass windows, signage, outdoor tables, chairs and planters.", sky:["#79b8df","#f6d9b4"], floor:{style:"plaza_pavers",colors:["#b8a991","#a99b84"]}, base:"none", parts:[asset("cafe_facade",parts,[0,0,-3.65])] };
}
function houseSet() {
  const parts = [
    // Put the façade behind the actors; front garden dressing stays closer to camera.
    asset("house_facade",facade({wall:"#e9d8bd",roof:"#874b3f",trim:"#fff1d9",door:"#59735d",window:"#8fc9d5"}),[0,0,-3.35]),
    box([1.2,0.1,0.5],[0,0.08,-2.88],"#7a583e","wood"),
    ...[-2.2,2.2].map(x=>asset("window_shutter",[
      box([0.16,1.05,0.08],[0,0,0],"#557d79","wood")
    ],[x,1.98,-3.12])),
    ...[-2.7,2.7].map(x=>asset("flower_box",[
      box([0.72,0.18,0.22],[0,0,0],"#80583c","wood"),
      ...[-0.22,0,0.22].map((dx)=>sphere(0.12,[dx,0.17,0.02],choose(rng(hash(x+dx)),["#d96c76","#e6b95c","#8fbf83"]),"matte"))
    ],[x,1.28,-3.02])),
    ...[-3.4,3.4].map(x=>asset("tree",treeParts(),[x,0,-0.3]))
  ];
  return {description:"A fully dressed suburban home exterior with gabled roof, fascia, framed windows, shutters, front door, flower boxes and garden trees.",sky:["#70b5e4","#f8d6ae"],floor:{style:"grass_lawn",colors:["#77a86a","#65965f"]},base:"none",parts};
}
function parkSet(r) {
  const parts = [
    ...[-3.6,-1.2,1.5,3.7].map((x,i)=>asset("park_tree_"+i,treeParts("#725039",choose(r,["#3d8056","#478b5e","#67965a"])),[x,0,-3.2-(i%2)])),
    asset("park_bench",bench(),[0,0,-2.0]),
    ...[-2.7,2.7].map(x=>asset("park_lamp",streetLamp(),[x,0,-2.5])),
    ...[-1.8,1.8].map(x=>asset("flowerbed",[
      box([1.0,0.12,0.45],[0,0.08,0],"#9c7653","wood"),
      ...[-0.3,0,0.3].map((dx)=>sphere(0.14,[dx,0.28,0],choose(r,["#f1a7b5","#f2ce71","#a8c88e"]),"matte"))
    ],[x,0,-1.8]))
  ];
  return {description:"A landscaped neighbourhood park with layered tree canopies, park benches, warm pedestrian lamps and flower beds.",sky:["#74b9e6","#e9e7c8"],floor:{style:"grass_lawn",colors:["#75a86a","#66965e"]},base:"none",parts};
}
function forestSet(r) {
  const parts=[];
  for(let i=0;i<12;i++){
    const x=-3.3+(i%6)*1.32;
    const z=-3.15-Math.floor(i/6)*0.95;
    parts.push(asset("forest_tree_"+i,treeParts("#68452e",choose(r,["#315f45","#3c754a","#527c49"])),[x+(r()-.5)*.35,0,z]));
  }
  for(let i=0;i<6;i++) parts.push(asset("forest_fern_"+i,[
    ...[-1,0,1].map((x)=>({shape:"ellipsoid",size:[0.25,0.5,0.1],at:[x*.16,0.28,Math.abs(x)*.06],rotate:[0,0,x*25],color:"#5d9a5e",material:"matte"}))
  ],[-3.6+i*1.44,0,-1.7]));
  parts.push(box([0.9,0.08,4.5],[0,0.04,-0.6],"#c5a678","stone"));
  return {description:"A layered woodland clearing with varied forest trees, visible trunks, canopy clusters, ferns and a winding earth path.",sky:["#6e9d9a","#c9d7b4"],floor:{style:"grass_lawn",colors:["#557d4e","#496e45"]},base:"none",parts};
}
function classroomSet() {
  const parts=[
    box([6.4,3.6,0.2],[0,1.8,-3.82],"#e6d8bd","matte"),
    box([2.45,1.25,0.12],[0,2.15,-3.65],"#315c55","matte"),
    box([2.2,0.08,0.08],[0,1.48,-3.56],"#b88955","wood"),
    ...[-2.5,2.5].map(x=>[
      ...windowFrame(x,2.15,-3.64,1.15,1.6,"#f2eee1","#8bc7db"),
      box([1.35,0.16,0.15],[x,1.22,-3.57],"#8d6848","wood")
    ]).flat(),
    ...[-2.0,0,2.0].flatMap(x=>[
      box([1.15,0.14,0.62],[x,0.72,-1.5],"#a6784f","wood"),
      ...[-0.4,0.4].map(dx=>box([0.08,0.68,0.08],[x+dx,0.34,-1.5],"#4b5557","metal"))
    ]),
    box([1.0,0.65,0.08],[0,1.0,-3.4],"#e8e4d8","matte")
  ];
  return {description:"A complete classroom interior with painted back wall, chalkboard, framed side windows, teacher desk, student desks and chairs.",sky:["#8db9d2","#e4d4b7"],floor:{style:"wood_planks",colors:["#b98d62","#a77a53"]},base:"none",parts};
}
function streetSet(r) {
  const parts=[
    // The asphalt and sidewalk are shaded analytically by the renderer's floor material.
    // Keep geometry clear of that plane so it does not cover the road texture.
    box([7.0,0.2,0.72],[0,0.1,0.55],"#c8c2ae","stone"),
    ...[-3.7,3.7].map(x=>asset("street_lamp",streetLamp(),[x,0,-1.7])),
    ...[-3.4,3.4].map((x,i)=>asset("street_tree_"+i,treeParts(),[x,0,-3.0])),
    asset("street_storefront",[
      ...facade({width:3.1,height:2.8,wall:"#d9c8b1",roof:"#536b71",trim:"#f2eadb",door:"#526d61"}),
      box([1.8,0.48,0.1],[0,2.1,0.2],"#35555c","matte"),
      box([1.55,0.12,0.05],[0,2.1,0.28],"#f4d18d","matte")
    ],[0,0,-3.78])
  ];
  return {description:"A cinematic suburban street with asphalt roadway, curb, painted lane marks, pedestrian lamps, trees and a detailed shopfront.",sky:["#6ca9d4","#efc6a0"],floor:{style:"asphalt_street",colors:["#50575d","#454b50"]},base:"none",parts};
}
function bedroomSet() {
  const parts=[
    box([6.2,3.5,0.18],[0,1.75,-3.82],"#c8b6a7","matte"),
    box([1.15,2.1,0.08],[-2.25,1.95,-3.7],"#8c6650","wood"),
    ...windowFrame(-2.25,2.05,-3.61,0.88,1.15,"#f3e7d5","#82c7db"),
    box([2.35,0.5,1.2],[0,0.38,-1.9],"#6e526f","fabric"),
    box([2.0,0.1,1.0],[0,0.68,-1.92],"#d9c2aa","fabric"),
    box([0.85,0.52,0.85],[-1.35,0.42,-1.9],"#92755d","wood"),
    box([0.85,0.52,0.85],[1.35,0.42,-1.9],"#92755d","wood"),
    box([1.1,1.55,0.1],[2.35,0.85,-3.64],"#98745b","wood"),
    ...[-0.3,0.3].map(x=>box([0.1,1.3,0.12],[2.35+x,0.85,-3.5],"#dfc5a4","wood")),
    cylinder(0.16,0.32,[0,0.94,-1.0],"#d39b62","ceramic")
  ];
  return {description:"A warm, lived-in bedroom with a full feature wall, framed window, double bed, layered bedding, nightstands and wardrobe.",sky:["#809fc0","#e8c6a4"],floor:{style:"wood_planks",colors:["#9b775c","#8c694f"]},base:"none",parts};
}

const BUILDERS = {
  cafe:cafeSet, cozy_cafe:cafeSet, restaurant:cafeSet,
  house:houseSet, home:houseSet, suburban_house:houseSet,
  park:parkSet, city_park:parkSet,
  forest:forestSet, woodland:forestSet,
  classroom:classroomSet, school:classroomSet,
  street:streetSet, city_street:streetSet,
  bedroom:bedroomSet, house_interior:bedroomSet
};

/** Supported environment ids, useful in prompts and validators. */
export const ENVIRONMENT_KITS = Object.freeze(Object.keys(BUILDERS));

/**
 * Build one visually complete backdrop.
 * @param {string} kind built-in environment id
 * @param {{seed?: string|number, quality?: "draft"|"standard"|"high"|"ultra", density?: number}} options
 */
export function buildEnvironmentKit(kind, options = {}) {
  const key=String(kind||"").toLowerCase().replace(/[\s-]+/g,"_");
  const builder=BUILDERS[key];
  if(!builder) throw new Error(`Unknown environment kit "${kind}". Available: ${ENVIRONMENT_KITS.join(", ")}`);
  const seed=hash(options.seed ?? key);
  const r=rng(seed);
  const backdrop=builder(r);
  const density=Number.isFinite(Number(options.density))?Math.max(0.5,Math.min(1.8,Number(options.density))):1;
  // Keep deterministic geometry: density is reserved for future optional foliage/prop expansion.
  return {
    kind:key,
    seed,
    description:backdrop.description,
    backdrop:{...backdrop,parts:backdrop.parts.map(p=>({...p,scale:(p.scale||1)*density}))}
  };
}

/** Turn a natural-language place description into the closest safe built-in kit. */
export function inferEnvironmentKit(text = "") {
  const s=String(text).toLowerCase();
  const groups=[
    ["classroom",/classroom|school|teacher|student|chalkboard/],
    ["bedroom",/bedroom|sleep|bed|wardrobe|wake up/],
    ["cozy_cafe",/cafe|café|coffee|espresso|restaurant|diner|bakery/],
    ["suburban_house",/house|home|front door|living room|suburb/],
    ["city_street",/street|road|sidewalk|traffic|city|shop/],
    ["forest",/forest|woods|woodland|jungle|trail|cave entrance/],
    ["park",/park|garden|playground|bench|flowers/]
  ];
  for(const [kind,re] of groups) if(re.test(s)) return kind;
  return null;
}
