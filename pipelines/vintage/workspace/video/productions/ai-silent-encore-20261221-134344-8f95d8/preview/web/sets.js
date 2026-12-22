// Open-front stages share a clear acting area facing the camera (+z).
import * as THREE from './three.module.js';

export const SETS = {
  "city": "downtown plaza",
  "home": "living room",
  "street": "residential sidewalk",
  "hospital": "hospital waiting room"
};

function randomFor(seed) {
  let state = seed >>> 0;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 4294967296;
  };
}

export function buildSet(id, seed, { add, grp, tbox, toon, texOf }) {
  if (!Object.hasOwn(SETS, id)) throw new Error(`Unknown Vintage set: ${id}`);
  const rng = randomFor(seed);
  const pick = (items) => items[Math.floor(rng() * items.length)];
  const root = grp();
  const materials = new Map();
  function material(color) {
    if (!materials.has(color)) materials.set(color, toon(color));
    return materials.get(color);
  }
  const box = (w, h, d, x, y, z, color) =>
    add(tbox(w, h, d, material(color)), x, y, z, root);
  const cream = '#fff0d6', trim = '#604752', glass = '#a0ced1', green = '#588572';
  const accent = pick(['#df8b70', '#689a96', '#c69954', '#a0799f']);
  const side = rng() < 0.5 ? -1 : 1;
  const offset = (rng() - 0.5) * 1.2;
  function sign(text, width, x, y, z, color) {
    const canvas = document.createElement('canvas');
    canvas.width = 512; canvas.height = 128;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = color; ctx.fillRect(0, 0, 512, 128);
    ctx.strokeStyle = cream; ctx.lineWidth = 6; ctx.strokeRect(10, 10, 492, 108);
    ctx.font = 'bold 58px Georgia'; ctx.fillStyle = cream; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText(text, 256, 68, 465);
    add(new THREE.Mesh(new THREE.PlaneGeometry(width, width / 4), toon(0, texOf(canvas))),
      x, y, z, root, false);
  }
  function windowAt(x, y, z, w = 1.25, h = 1.45) {
    box(w + 0.16, h + 0.16, 0.08, x, y, z, trim);
    box(w, h, 0.06, x, y, z + 0.06, glass);
    box(0.06, h, 0.05, x, y, z + 0.1, cream);
    box(w, 0.06, 0.05, x, y, z + 0.1, cream);
  }
  function plant(x, z) {
    box(0.58, 0.45, 0.58, x, 0.225, z, accent);
    for (let i = 0; i < 3; i++) {
      add(new THREE.Mesh(new THREE.SphereGeometry(0.33, 12, 8), material(green)),
        x + (i - 1) * 0.21, 0.72 + (i % 2) * 0.17, z, root);
    }
  }
  function seat(x, z, w, color) {
    box(w, 0.16, 0.62, x, 0.38, z, color);
    box(w, 0.47, 0.13, x, 0.66, z - 0.26, color);
    for (const dx of [-w * 0.39, w * 0.39]) {
      box(0.12, 0.32, 0.48, x + dx, 0.16, z, trim);
    }
  }

  if (id === 'home' || id === 'hospital') {
    const home = id === 'home';
    box(22, 0.2, 20, 0, -0.105, 0, home ? '#bd8c68' : '#c9d4c8');
    box(20, 7, 0.22, 0, 3.5, -4.7, home ? '#e5c4a0' : '#e5ead7');
    box(20, 1.08, 0.06, 0, 0.54, -4.56, home ? '#c29c7c' : '#8db7aa');
    for (let i = -10; i <= 10; i++) {
      box(0.02, 0.01, 19, i * (home ? 0.55 : 0.9), 0.002, 0, home ? '#a67458' : '#a9b9af');
    }
    if (home) {
      windowAt(side * (0.95 + offset), 2.45, -4.52, 2.3, 1.75);
      seat(-side * (1.3 - offset), -3.2, 2.7, accent);
      box(3.7, 0.024, 2.4, offset, 0.012, -0.25, '#a66f6d');
      box(3.42, 0.026, 2.15, offset, 0.023, -0.25, '#c88f7e');
      const shelfX = side * 2.9;
      box(0.86, 1.42, 0.44, shelfX, 0.71, -3.95, trim);
      for (let row = 0; row < 2; row++) {
        for (let i = 0; i < 5; i++) {
          const h = 0.27 + rng() * 0.2;
          box(0.105, h, 0.1, shelfX - 0.28 + i * 0.14, 0.17 + row * 0.64 + h / 2,
            -3.69, pick([cream, accent, glass, '#bb7458']));
        }
      }
    } else {
      const deskX = side * (1.4 + offset);
      box(2.15, 1.02, 0.76, deskX, 0.51, -3.65, green);
      box(2.24, 0.12, 0.83, deskX, 1.07, -3.65, cream);
      box(0.48, 0.34, 0.08, deskX + 0.49, 1.34, -3.74, trim);
      sign('RECEPTION', 2.25, deskX, 2.62, -4.45, '#426e69');
      const chairsX = -side * (1.25 - offset);
      seat(chairsX - 0.44, -3.2, 0.73, '#7da4ab');
      seat(chairsX + 0.44, -3.2, 0.73, '#7da4ab');
      box(0.34, 0.9, 0.055, chairsX, 2.35, -4.47, '#538e81');
      box(0.9, 0.34, 0.055, chairsX, 2.35, -4.46, '#538e81');
    }
    plant(side * 3.6, -2.9);
    return;
  }

  const city = id === 'city';
  box(72, 0.2, 62, 0, -0.11, -7, city ? '#868892' : '#759078');
  box(55, 0.04, 4.7, 0, -0.024, 0, '#ccc0aa');
  box(55, 0.04, 4.8, 0, -0.045, -4.8, '#5b606d');
  for (let i = -7; i <= 7; i++) {
    box(1.16, 0.016, 0.09, i * 3.35 + offset, -0.015, -4.95, cream);
    box(0.026, 0.012, 4.7, i * 1.36, 0.002, 0, '#ac9d89');
  }
  for (let i = -4; i <= 4; i++) {
    const x = i * (city ? 3.3 : 3.95) + offset;
    const z = -8.7 - rng() * 1.4;
    const h = city ? 5.2 + rng() * 5 : 2.7 + rng() * 0.85;
    const color = pick([accent, '#b68d83', '#849ba2', '#d2ab82', '#aaa392']);
    box(3.02, h, 3, x, h / 2, z, color);
    box(3.17, 0.17, 3.13, x, h, z, trim);
    for (let y = 2.15; y < h - 0.35; y += 1.42) {
      for (const dx of [-0.73, 0.73]) windowAt(x + dx, y, z + 1.525, 0.76, 0.92);
    }
    box(0.86, 1.45, 0.09, x, 0.72, z + 1.53, trim);
    if (!city) {
      const roof = add(new THREE.Mesh(new THREE.ConeGeometry(2.35, 1.45, 4), material(trim)),
        x, h + 0.79, z, root);
      roof.rotation.y = Math.PI / 4;
      plant(x + 1.1, z + 1.95);
    }
  }
  if (city) {
    const crossingX = side * (1.25 + offset);
    for (let i = 0; i < 5; i++) {
      box(1.55, 0.025, 0.32, crossingX, -0.011, -3.05 - i * 0.56, cream);
    }
    sign('MARKET', 2.2, offset, 2.6, -6.99, '#704857');
  } else {
    for (const x of [side * 2.15 + offset, -side * 3.1]) {
      box(0.12, 0.87, 0.12, x, 0.435, -2.07, trim);
      box(0.48, 0.31, 0.43, x, 0.86, -2.07, accent);
      box(0.095, 0.19, 0.025, x + 0.11, 0.98, -1.84, '#ba544d');
    }
  }
  seat(-side * 1.95, -1.57, 1.55, '#af795f');
  plant(side * 2.95 + offset, -1.62);
}
