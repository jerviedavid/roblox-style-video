// Reusable illustrated news assets. All coordinates use the 1080 x 1920 canvas.
const W = 1080;
const rect = (c, x, y, w, h, color) => { c.fillStyle = color; c.fillRect(x, y, w, h); };
const circle = (c, x, y, r, color) => { c.fillStyle = color; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill(); };
const poly = (c, points, color) => {
  c.fillStyle = color; c.beginPath(); c.moveTo(...points[0]);
  for (const point of points.slice(1)) c.lineTo(...point);
  c.closePath(); c.fill();
};
const text = (c, value, x, y, size, color, weight = 700, align = 'left') => {
  c.fillStyle = color; c.font = `${weight} ${size}px Georgia, serif`; c.textAlign = align;
  c.fillText(value, x, y); c.textAlign = 'left';
};

function stars(c, x, y, r, color) {
  const points = [];
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + i * Math.PI / 5, d = i % 2 ? r * .42 : r;
    points.push([x + Math.cos(a) * d, y + Math.sin(a) * d]);
  }
  poly(c, points, color);
}

export function flag(c, x, y, country, scale = 1) {
  c.save(); c.translate(x, y); c.scale(scale, scale);
  rect(c, -5, -12, 9, 258, '#dac699');
  if (country === 'us') {
    rect(c, 4, 0, 144, 90, '#f4e7ca');
    for (let i = 0; i < 7; i++) rect(c, 4, i * 13, 144, 7, '#ac453e');
    rect(c, 4, 0, 62, 49, '#263f61');
    for (let row = 0; row < 3; row++) for (let col = 0; col < 4; col++) stars(c, 13 + col * 14, 8 + row * 15, 3.5, '#fff3d4');
  } else {
    rect(c, 4, 0, 144, 90, '#a93032');
    stars(c, 30, 25, 16, '#edcb77');
    [[52, 10], [61, 22], [60, 35], [50, 45]].forEach(([a, b]) => stars(c, a, b, 5, '#edcb77'));
  }
  c.restore();
}

export function leader(c, x, y, person, scale = 1, animation = {}) {
  c.save(); c.translate(x, y); c.scale(scale, scale);
  const trump = person === 'trump';
  const t = animation.time ?? 0;
  const phase = trump ? 0 : 1.3;
  const expression = animation.expression ?? 'neutral';
  const gesture = animation.gesture ?? 'idle';
  const skin = trump ? '#e5a078' : '#dbad88';
  const hair = trump ? '#e7cc88' : '#25282b';
  const armMotion = gesture === 'gesture' ? Math.sin(t * 2.4 + phase) * 22 : Math.sin(t * 1.1 + phase) * 5;
  poly(c, [[-85, 205], [-115 - armMotion, 246], [-105 - armMotion, 269], [-48, 239]], '#314a62');
  poly(c, [[85, 205], [115 + armMotion, 246], [105 + armMotion, 269], [48, 239]], '#314a62');
  circle(c, -109 - armMotion, 259, 14, skin);
  circle(c, 109 + armMotion, 259, 14, skin);
  poly(c, [[-110, 340], [-95, 205], [-55, 177], [55, 177], [95, 205], [110, 340]], '#1a3047');
  poly(c, [[-52, 180], [0, 298], [52, 180]], '#f5ead5');
  poly(c, [[-15, 205], [15, 205], [11, 225], [24, 290], [0, 310], [-24, 290], [-11, 225]], trump ? '#a93d39' : '#507a91');
  poly(c, [[-89, 205], [-48, 180], [-10, 290], [-47, 258]], '#314a62');
  poly(c, [[89, 205], [48, 180], [10, 290], [47, 258]], '#314a62');
  rect(c, -34, 144, 68, 49, skin);
  c.save();
  c.translate(0, 155);
  c.rotate(Math.sin(t * .85 + phase) * .045);
  c.translate(0, -155);
  circle(c, -75, 96, 17, skin); circle(c, 75, 96, 17, skin);
  c.fillStyle = skin; c.beginPath(); c.ellipse(0, 92, 75, 99, 0, 0, Math.PI * 2); c.fill();
  if (trump) {
    poly(c, [[-74, 66], [-73, 24], [-53, -5], [-9, -15], [37, -9], [70, 18], [76, 51], [52, 35], [12, 27], [-17, 34], [-48, 47]], hair);
    poly(c, [[-64, 32], [-40, 4], [5, -8], [48, 3], [68, 21], [10, 16], [-32, 28]], '#f3dfaa');
  } else {
    poly(c, [[-75, 66], [-77, 29], [-59, -4], [-21, -19], [25, -18], [60, -3], [76, 30], [73, 65], [58, 42], [31, 31], [-9, 29], [-48, 40]], hair);
    poly(c, [[-62, 26], [-43, 4], [5, -9], [45, 2], [62, 21], [5, 14]], '#353a3c');
  }
  const browY = expression === 'concerned' ? 71 : expression === 'happy' ? 78 : 75;
  rect(c, -54, browY, 40, 6, trump ? '#a47759' : '#493e37');
  rect(c, 14, browY, 40, 6, trump ? '#a47759' : '#493e37');
  const blink = (t + phase) % 4.7 < .13;
  if (blink) {
    rect(c, -39, 92, 14, 3, '#303337'); rect(c, 25, 92, 14, 3, '#303337');
  } else {
    circle(c, -32, 93, 5, '#303337'); circle(c, 32, 93, 5, '#303337');
  }
  c.strokeStyle = '#a56d59'; c.lineWidth = 4;
  c.beginPath(); c.moveTo(-16, expression === 'concerned' ? 147 : 140);
  c.quadraticCurveTo(0, expression === 'happy' ? 155 : expression === 'concerned' ? 137 : 145, 16, expression === 'concerned' ? 147 : 140);
  c.stroke();
  c.restore();
  rect(c, -84, 321, 168, 5, '#607082');
  c.restore();
}

export function chip(c, x, y, scale = 1, angle = 0) {
  c.save(); c.translate(x, y); c.rotate(angle); c.scale(scale, scale);
  for (let i = -3; i <= 3; i++) {
    rect(c, i * 38 - 8, -150, 16, 38, '#ddba72'); rect(c, i * 38 - 8, 112, 16, 38, '#ddba72');
    rect(c, -150, i * 38 - 8, 38, 16, '#ddba72'); rect(c, 112, i * 38 - 8, 38, 16, '#ddba72');
  }
  rect(c, -120, -120, 240, 240, '#152f42'); rect(c, -104, -104, 208, 208, '#28717b');
  rect(c, -88, -88, 176, 176, '#13374a');
  for (let i = -2; i <= 2; i++) {
    rect(c, -78, i * 30, 156, 2, '#5798a0'); rect(c, i * 30, -78, 2, 156, '#5798a0');
  }
  rect(c, -50, -50, 100, 100, '#dbbd78'); rect(c, -38, -38, 76, 76, '#173b4b');
  text(c, 'CHIP', 0, 12, 24, '#f4ddaa', 700, 'center');
  c.restore();
}

export function summit(c, t, options = {}) {
  rect(c, 0, 295, W, 1130, '#d7c6a1');
  rect(c, 0, 295, W, 60, '#76523e');
  for (let x = 70; x < W; x += 240) {
    rect(c, x, 360, 140, 740, '#b9a17c');
    rect(c, x + 17, 380, 106, 650, '#ecdab5');
    rect(c, x + 26, 390, 88, 620, '#c6b592');
  }
  rect(c, 190, 436, 700, 439, '#766f60');
  rect(c, 209, 454, 662, 403, '#b4c8c0');
  for (let i = 0; i < 10; i++) {
    const h = 70 + (i * 47 % 140);
    rect(c, 214 + i * 67, 817 - h, 55, h, i % 2 ? '#718d86' : '#7b9992');
  }
  rect(c, 530, 454, 18, 403, '#e5d6b8');
  rect(c, 209, 630, 662, 13, '#e5d6b8');
  flag(c, 116, 620, 'us', .95); flag(c, 814, 620, 'china', .95);
  circle(c, 540, 397, 12, '#f1d89b');
  rect(c, 537, 307, 6, 90, '#b18b56');
  for (let i = -2; i <= 2; i++) circle(c, 540 + i * 36, 411 + Math.abs(i) * 7, 11, '#f4dfad');
  leader(c, 345 + Math.sin(t * .7) * 7, 810 + Math.sin(t * 1.1) * 5, 'trump', 1.05, { time: t, ...options.trump });
  leader(c, 735 + Math.sin(t * .7 + .6) * 7, 810 + Math.sin(t * 1.1 + .6) * 5, 'xi', 1.05, { time: t, ...options.xi });
  poly(c, [[65, 1223], [1015, 1223], [944, 1395], [136, 1395]], '#5a3d32');
  poly(c, [[65, 1207], [1015, 1207], [975, 1253], [105, 1253]], '#977050');
  rect(c, 300, 1235, 125, 35, '#e1cc9f'); rect(c, 654, 1235, 125, 35, '#e1cc9f');
  text(c, 'TRUMP', 362, 1260, 21, '#4d4036', 700, 'center'); text(c, 'XI', 716, 1260, 21, '#4d4036', 700, 'center');
  rect(c, 515, 1164, 50, 45, '#e0cfaa'); circle(c, 540, 1146, 22, '#9b5b4a');
}

export function fabrication(c, t, options = {}) {
  rect(c, 0, 295, W, 1130, '#263e4d');
  for (let x = 20; x < W; x += 180) {
    rect(c, x, 380, 150, 610, '#3c5965'); rect(c, x + 12, 393, 126, 575, '#6d9694');
    rect(c, x + 20, 405, 110, 550, '#325769');
    for (let y = 425; y < 940; y += 84) rect(c, x + 30, y, 90, 4, '#7da9a0');
  }
  rect(c, 0, 1045, W, 380, '#1d303c');
  poly(c, [[0, 1030], [1080, 1030], [1080, 1085], [0, 1085]], '#c6b187');
  for (let x = 0; x < 1080; x += 90) circle(c, x + (t * 15 % 90), 1062, 7, '#564b40');
  for (let i = -1; i < 4; i++) chip(c, 160 + i * 300 + (t * 18 % 300), 840, .54, -.1);
  rect(c, 170, 1140, 740, 170, '#d8c49c');
  text(c, options.line1 ?? 'SEMICONDUCTOR SUPPLY', 540, 1205, 35, '#304250', 700, 'center');
  text(c, options.line2 ?? 'CHIP PRODUCTION', 540, 1260, 53, '#304250', 700, 'center');
}

export function aiRoom(c, t, options = {}) {
  rect(c, 0, 295, W, 1130, '#1e3341');
  for (let x = 40; x < 1080; x += 175) {
    rect(c, x, 400, 140, 735, '#263f4c');
    for (let y = 425; y < 1100; y += 92) {
      rect(c, x + 12, y, 116, 67, '#162d39');
      for (let j = 0; j < 5; j++) circle(c, x + 28 + j * 20, y + 34, 4, (j + Math.floor(t)) % 3 ? '#74a59a' : '#e5ba70');
    }
  }
  circle(c, 540, 820, 305, '#d5c29a');
  circle(c, 540, 820, 278, '#294f58');
  circle(c, 540, 820, 245, '#183845');
  chip(c, 540, 816, 1.1, Math.sin(t * .3) * .04);
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4 + t * .08;
    circle(c, 540 + Math.cos(a) * 215, 820 + Math.sin(a) * 215, 9, '#e5c986');
  }
  text(c, options.line1 ?? 'AI  /  GOVERNANCE  /  RISK', 540, 1254, 35, '#f0d9a8', 700, 'center');
}

export function diplomacy(c, t, options = {}) {
  rect(c, 0, 295, W, 1130, '#d6c6a5');
  rect(c, 0, 295, W, 600, '#8eaaa4');
  circle(c, 540, 745, 285, '#d3c399');
  circle(c, 540, 745, 266, '#3d7480');
  // Stylized land shapes are illustrative rather than a geographic map.
  poly(c, [[345, 600], [413, 529], [481, 544], [520, 589], [475, 646], [456, 714], [406, 744], [366, 701]], '#c7c394');
  poly(c, [[576, 567], [645, 544], [721, 579], [760, 638], [720, 693], [662, 682], [641, 739], [590, 708], [569, 648]], '#c7c394');
  poly(c, [[488, 750], [541, 759], [570, 807], [552, 872], [507, 922], [484, 853]], '#c7c394');
  c.strokeStyle = '#e0d1a9'; c.lineWidth = 3; c.beginPath(); c.ellipse(540, 745, 130, 266, 0, 0, 7); c.stroke();
  c.beginPath(); c.ellipse(540, 745, 266, 95, 0, 0, 7); c.stroke();
  flag(c, 135, 870, 'us', 1.0); flag(c, 800, 870, 'china', 1.0);
  chip(c, 540, 750, .48, Math.sin(t * .4) * .07);
  rect(c, 115, 1170, 850, 150, '#f0e2c1');
  text(c, options.line1 ?? 'THE DETAILS MATTER', 540, 1266, 54, '#263d46', 700, 'center');
}
