// 台灣盃 2027RTC 航電艙（avbay）Three.js 模型。
// 尺寸取自 mechanical/cad/README.md（avbay v0.12）；PCB 與高度計依 DEC-004／DEC-006 更新：
//   · 商用高度計、電池盒、擋板與開關已取消 → 不建模
//   · PCB 為 4 層（1 備援、2 電源、3 主系統、4 通訊）→ 螺桿、螺帽與接頭數量隨之調整
// 座標：CAD 座標（mm），+Z 指向鼻錐尖端，+X 為脊柱／PCB 開口側，原點在艙壁板底面中心。
// 整個模型放在一個 rotation.x = -90°、scale = 0.1 的群組內（1 世界單位 = 1 cm，Y 軸朝上）。
import * as THREE from 'three';
import {
  makePCBTextures, makeLayerBump, makeNoise, makeBrushed, makeCellWrap, rng,
} from './textures.js';

const D2R = Math.PI / 180;
export const timeUniform = { value: 0 };

/* ------------------------------------------------------------------ 參數 */
export const P = {
  bulkhead: { r: 61, t: 6, lugR: 65, lugW: 24, lugCenter: -4.65 },
  pcb: { dia: 110, t: 1.6, slotHalf: 15, slotX: -24.5, holeR: 49, hole: 3.2, z: [16, 29.41, 42.82, 56.23], gap: 11.81 },
  cell: { d: 18.5, len: 65, x: [-10, 10], zLow: 12, zHigh: 85 },
  tray: { x: [-23.5, 20.5], half: 14, wall: 3, z: [6, 156] },
  bay: { half: [30, 40], r: 10, wall: 4, z: [110, 272], openHalf: 34, openZ: [114, 268] },
  cap: { z: [269, 276] },
  tracker: { size: [36, 57, 106], z0: 158 },
};
const PCB_TOP = P.pcb.z.map((z) => z + P.pcb.t);

/* ------------------------------------------------------------------ 幾何工具 */
function rrPts(hx, hy, r, seg = 8) {
  const pts = [];
  const corners = [[hx - r, hy - r, 0], [-hx + r, hy - r, 90], [-hx + r, -hy + r, 180], [hx - r, -hy + r, 270]];
  for (const [cx, cy, a0] of corners) {
    for (let i = 0; i <= seg; i++) {
      const a = (a0 + (90 * i) / seg) * D2R;
      pts.push(new THREE.Vector2(cx + r * Math.cos(a), cy + r * Math.sin(a)));
    }
  }
  return pts;
}
const shapeOf = (pts) => new THREE.Shape(pts);
function ext(shape, z0, z1, curve = 24) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: z1 - z0, bevelEnabled: false, curveSegments: curve });
  g.translate(0, 0, z0);
  return g;
}
/** 形狀座標 (shape.x = z, shape.y = y)，沿 X 軸從 x0 擠出到 x1。 */
function extX(shape, x0, x1) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: x1 - x0, bevelEnabled: false, curveSegments: 16 });
  g.translate(0, 0, -x1);
  g.rotateY(-Math.PI / 2);
  return g;
}
/** 圓形孔洞路徑 */
function holeAt(x, y, r) { const p = new THREE.Path(); p.absarc(x, y, r, 0, Math.PI * 2, true); return p; }
function cyl(r, h, x = 0, y = 0, z0 = 0, seg = 32) {
  const g = new THREE.CylinderGeometry(r, r, h, seg); g.rotateX(Math.PI / 2); g.translate(x, y, z0 + h / 2); return g;
}
/** 沿 Y 軸的圓柱（基底 y0，往 +y 或 -y 長） */
function cylY(r, len, x, y0, z, seg = 32) {
  const g = new THREE.CylinderGeometry(r, r, Math.abs(len), seg); g.translate(0, Math.abs(len) / 2, 0);
  if (len < 0) g.rotateX(Math.PI); g.translate(x, y0, z); return g;
}
/** 沿 X 軸的圓柱，從 x0 往 +x 長 len */
function cylX(r, len, x0, y, z, seg = 24) { const g = new THREE.CylinderGeometry(r, r, len, seg); g.rotateZ(-Math.PI / 2); g.translate(x0 + len / 2, y, z); return g; }
function box(sx, sy, sz, cx, cy, cz) { const g = new THREE.BoxGeometry(sx, sy, sz); g.translate(cx, cy, cz); return g; }
function hexGeo(r, h, x, y, z0) { const g = new THREE.CylinderGeometry(r, r, h, 6); g.rotateX(Math.PI / 2); g.translate(x, y, z0 + h / 2); return g; }
function lathe(profile) { const g = new THREE.LatheGeometry(profile.map(([r, h]) => new THREE.Vector2(r, h)), 40); g.rotateX(Math.PI / 2); return g; }
function sector(r0, r1, a0, a1, step = 2) {
  const s = new THREE.Shape(); const n = Math.max(2, Math.ceil(Math.abs(a1 - a0) / step));
  for (let i = 0; i <= n; i++) { const a = (a0 + ((a1 - a0) * i) / n) * D2R; (i ? s.lineTo : s.moveTo).call(s, r1 * Math.cos(a), r1 * Math.sin(a)); }
  for (let i = n; i >= 0; i--) { const a = (a0 + ((a1 - a0) * i) / n) * D2R; s.lineTo(r0 * Math.cos(a), r0 * Math.sin(a)); }
  return s;
}
function annulus(r0, r1) { const s = new THREE.Shape(); s.absarc(0, 0, r1, 0, Math.PI * 2, false); const h = new THREE.Path(); h.absarc(0, 0, r0, 0, Math.PI * 2, true); s.holes.push(h); return s; }
function merge(geos) { // 只在同材質的零件上使用；全部轉為非索引，避免屬性不一致
  const list = geos.map((g) => (g.index ? g.toNonIndexed() : g));
  const n = list.reduce((a, g) => a + g.attributes.position.count, 0);
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2);
  let o = 0;
  for (const g of list) {
    const c = g.attributes.position.count;
    pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3);
    if (g.attributes.uv) uv.set(g.attributes.uv.array, o * 2);
    o += c;
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  out.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return out;
}

/* ------------------------------------------------------------------ 材質 */
function makeMaterials() {
  const bump = makeLayerBump();
  const brushed = makeBrushed();
  const grain = makeNoise(256, 128, 40, 11, 1);
  const std = (o) => new THREE.MeshPhysicalMaterial(o);
  return {
    alu: std({ color: 0xcfd3da, metalness: 1, roughness: 0.42, roughnessMap: brushed, clearcoat: 0.1, clearcoatRoughness: 0.4 }),
    anodBlack: std({ color: 0x1b1d22, metalness: 0.9, roughness: 0.38 }),
    steel: std({ color: 0xc5c9cf, metalness: 1, roughness: 0.28 }),
    brass: std({ color: 0xd2a74a, metalness: 1, roughness: 0.3 }),
    gold: std({ color: 0xe2b94d, metalness: 1, roughness: 0.2 }),
    printed: std({ color: 0x424852, roughness: 0.6, metalness: 0.0, bumpMap: bump, bumpScale: 0.55, roughnessMap: grain, sheen: 0.5, sheenRoughness: 0.5, sheenColor: new THREE.Color(0x8aa0c0) }),
    printedLight: std({ color: 0x59606c, roughness: 0.55, metalness: 0.0, bumpMap: bump, bumpScale: 0.55, roughnessMap: grain, sheen: 0.5, sheenRoughness: 0.5, sheenColor: new THREE.Color(0x9fb4d4) }),
    petgOrange: std({ color: 0xf0792a, roughness: 0.28, metalness: 0, clearcoat: 0.6, clearcoatRoughness: 0.25, transparent: true, opacity: 0.88, bumpMap: bump, bumpScale: 0.6 }),
    black: std({ color: 0x131518, roughness: 0.45, metalness: 0.05 }),
    chip: std({ color: 0x0d0e10, roughness: 0.38, metalness: 0.1, clearcoat: 0.3 }),
    can: std({ color: 0xbfc4cc, metalness: 1, roughness: 0.34 }),
    passive: std({ color: 0xb59a6a, roughness: 0.5, metalness: 0.2 }),
    greenTerm: std({ color: 0x1f8f3d, roughness: 0.5 }),
    white: std({ color: 0xe8e8e2, roughness: 0.6 }),
    rubber: std({ color: 0x0c0d0f, roughness: 0.72, metalness: 0, sheen: 0.8, sheenColor: new THREE.Color(0x40485a), sheenRoughness: 0.4 }),
    ceramic: std({ color: 0xb9b19c, roughness: 0.5, clearcoat: 0.3 }),
    silverFoil: std({ color: 0x9aa3ae, metalness: 1, roughness: 0.42 }),
    nickel: std({ color: 0xb9b6ac, metalness: 1, roughness: 0.35 }),
    wireRed: std({ color: 0xc8262b, roughness: 0.5 }),
    wireBlack: std({ color: 0x161616, roughness: 0.5 }),
    cell: std({ color: 0xffffff, map: makeCellWrap(), roughness: 0.42, metalness: 0.1, clearcoat: 0.4 }),
    cellEnd: std({ color: 0xd8dade, metalness: 1, roughness: 0.25 }),
    pcbBlue: std({ color: 0x0f2b66, roughness: 0.5 }),
    nose: std({ color: 0xcfe6ff, roughness: 0.15, metalness: 0, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false, clearcoat: 1 }),
    noseLock: std({ color: 0x8c5a3a, roughness: 0.6, bumpMap: bump, bumpScale: 1 }),
    gasket: std({ color: 0x0a0a0a, roughness: 0.8 }),
    key: std({ color: 0x8a8f98, metalness: 0.6, roughness: 0.4 }),
  };
}

const mesh = (g, m, name) => { const o = new THREE.Mesh(g, m); o.castShadow = true; o.receiveShadow = true; if (name) o.name = name; return o; };

/** 每個零件都複製一份材質，避免高亮／淡化互相影響。 */
function own(group) {
  const seen = new Map();
  group.traverse((o) => {
    if (!o.material) return;
    if (!seen.has(o.material)) seen.set(o.material, o.material.clone());
    o.material = seen.get(o.material);
  });
}

/** 天線擺動：頂點著色器位移，z ∈ [0, len]。 */
function patchSway(material, len, phase, amp = 1) {
  material.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = timeUniform; sh.uniforms.uLen = { value: len }; sh.uniforms.uPhase = { value: phase }; sh.uniforms.uAmp = { value: amp };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uTime; uniform float uLen; uniform float uPhase; uniform float uAmp;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        float hh = clamp(position.z / uLen, 0.0, 1.0); hh = hh * hh;
        transformed.x += sin(uTime * 1.6 + uPhase) * uAmp * hh * uLen * 0.045;
        transformed.y += cos(uTime * 1.15 + uPhase * 1.7) * uAmp * hh * uLen * 0.03;`);
  };
  material.customProgramCacheKey = () => `sway${len}`;
  material.needsUpdate = true;
}

/* ------------------------------------------------------------------ 主建構 */
export function buildAvbay() {
  const M = makeMaterials();
  const root = new THREE.Group();
  root.rotation.x = -Math.PI / 2;
  root.scale.setScalar(0.1);
  const parts = {};

  function part(id, name, group, o = {}) {
    group.userData.partId = id;
    const p = { id, name, group, explode: new THREE.Vector3(...(o.explode || [0, 0, 0])), focus: o.focus || [0, 0, 100], radius: o.radius || 60, accent: o.accent || '#3fd8ff', ghostable: o.ghostable !== false, meshes: [] };
    parts[id] = p;
    (o.parent || root).add(group);
    return p;
  }
  function finalize() {
    for (const p of Object.values(parts)) {
      own(p.group);
      p.meshes = [];
      (function walk(o) { for (const c of o.children) { if (c.userData.partId && c !== p.group) continue; if (c.isMesh) p.meshes.push(c); walk(c); } })(p.group);
    }
  }

  /* ---------- 鼻錐與旋轉卡扣 ---------- */
  {
    const g = new THREE.Group();
    const prof = [[0, 66], [80, 66], [80.01, 70], [100, 69.8], [115, 69.3], [135, 68.5], [155, 67.4], [170, 66], [190, 64.3], [205, 62.3],
      [225, 60], [240, 57.4], [260, 54.5], [280, 51.3], [295, 47.8], [315, 44], [330, 39.9], [350, 35.5], [370, 30.7], [385, 25.7],
      [405, 20.3], [425, 14.6], [440, 8.6], [460, 2.3], [465, 0]];
    const outer = prof.map(([s, r]) => [s <= 80 ? 70 : r + 4, s - 5.5]);
    outer[outer.length - 1] = [4, 465 - 5.5 + 0.5];
    const inner = prof.map(([s, r]) => [r, s - 5.5]).reverse();
    g.add(mesh(lathe([...outer, [0, 466 - 5.5], ...inner]), M.nose, 'nose-shell'));
    g.children[0].castShadow = false;
    // 座環、卡榫、止擋、防鬆鍵、墊片、定心環
    g.add(mesh(ext(annulus(56.5, 66), 7.5, 15.5, 48), M.noseLock, 'seat-ring'));
    for (let k = 0; k < 6; k++) {
      const a = k * 60;
      g.add(mesh(ext(sector(61.5, 66, a - 17, a + 17), -5.5, -0.5), M.noseLock, 'latch'));
      g.add(mesh(ext(sector(61.5, 66, a + 7.7, a + 17), -0.5, 6), M.noseLock, 'stop'));
    }
    for (const a of [-30, 150]) g.add(mesh(ext(sector(61.5, 65.5, a - 12.7, a + 12.7), 0, 6), M.key, 'lock-key'));
    g.add(mesh(ext(annulus(56.5, 65), 6, 7.5, 48), M.gasket, 'gasket'));
    g.add(mesh(ext(annulus(47, 51), 262, 272, 48), M.noseLock, 'centering-ring'));
    part('nose', '鼻錐 NOSE_v1 與旋轉卡扣', g, { focus: [0, 0, 8], radius: 90, accent: '#9ab6d6', ghostable: true });
  }

  /* ---------- 艙壁板與吊環 ---------- */
  {
    const g = new THREE.Group(); const b = P.bulkhead;
    const s = new THREE.Shape(); const pts = [];
    for (let a = 0; a < 360; a += 0.75) {
      let r = b.r;
      for (let k = 0; k < 6; k++) { const c = k * 60 + b.lugCenter; let d = ((a - c + 540) % 360) - 180; if (Math.abs(d) <= b.lugW / 2) r = b.lugR; }
      pts.push(new THREE.Vector2(r * Math.cos(a * D2R), r * Math.sin(a * D2R)));
    }
    s.setFromPoints(pts);
    for (let k = 0; k < 4; k++) { const a = (45 + 90 * k) * D2R; s.holes.push(holeAt(P.pcb.holeR * Math.cos(a), P.pcb.holeR * Math.sin(a), 1.6)); }
    for (const [x, y] of [[-21, 17.5], [-21, -17.5], [18, 17.5], [18, -17.5]]) s.holes.push(holeAt(x, y, 2.25));
    s.holes.push(holeAt(-40, 0, 5));
    g.add(mesh(ext(s, 0, 6, 8), M.alu, 'bulkhead'));
    // 吊環：桿徑 10、彎曲中心半徑 15，最低點 z = −26
    const path = []; for (let i = 0; i <= 24; i++) { const a = Math.PI + (Math.PI * i) / 24; path.push(new THREE.Vector3(0, 15 * Math.cos(a) * -1, -6 + 15 * Math.sin(a))); }
    path.unshift(new THREE.Vector3(0, 15, 1.5)); path.push(new THREE.Vector3(0, -15, 1.5));
    g.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(path, false, 'centripetal'), 96, 5, 16), M.steel, 'eyebolt'));
    part('bulkhead', '艙壁板與吊環', g, { explode: [0, 0, -50], focus: [0, 0, 0], radius: 75, accent: '#cfd3da' });
  }

  /* ---------- 桿件：M3 螺桿與螺帽 ---------- */
  {
    const g = new THREE.Group(); const top = PCB_TOP[3];
    for (let k = 0; k < 4; k++) {
      const a = (45 + 90 * k) * D2R, x = P.pcb.holeR * Math.cos(a), y = P.pcb.holeR * Math.sin(a);
      g.add(mesh(cyl(1.5, top + 3.6, x, y, 0, 20), M.steel, 'rod'));
      g.add(mesh(hexGeo(3.2, 2.4, x, y, top), M.steel, 'nut'));
    }
    part('hardware', 'M3 貫穿螺桿與螺帽', g, { focus: [34, 34, 60], radius: 40, accent: '#c5c9cf' });
  }

  /* ---------- PCB 疊層 ---------- */
  const LAYERS = [
    { id: 'l1', name: 'L1 備援層', color: '#7a3d0a', trace: '#d98f3c', accent: '#ffa94d', silk: 'L1 BACKUP', sub: 'STM32L476 · 433 MHz', seed: 11 },
    { id: 'l2', name: 'L2 電源層', color: '#6b1220', trace: '#d4576b', accent: '#ff5c7a', silk: 'L2 POWER', sub: 'PROTECT · BUCK/BOOST', seed: 23 },
    { id: 'l3', name: 'L3 主系統層', color: '#0e2f6b', trace: '#4f86d9', accent: '#4da3ff', silk: 'L3 MAIN', sub: 'STM32F405 · SENSORS', seed: 37 },
    { id: 'l4', name: 'L4 通訊層', color: '#3a1d6e', trace: '#8d6bd6', accent: '#b78bff', silk: 'L4 COMM', sub: '923 MHz · ANT I/F', seed: 41 },
  ];
  const boardShape = () => {
    const s = new THREE.Shape(); const R = 55, h = P.pcb.slotHalf, x0 = P.pcb.slotX;
    const a0 = Math.asin(h / R), tipX = R * Math.cos(a0);
    s.absarc(0, 0, R, a0, Math.PI * 2 - a0, false);
    s.lineTo(x0 + 6, -h); s.absarc(x0 + 6, -h + 6, 6, -Math.PI / 2, -Math.PI, true);
    s.lineTo(x0, h - 6); s.absarc(x0 + 6, h - 6, 6, Math.PI, Math.PI / 2, true);
    s.lineTo(tipX, h); s.closePath();
    for (let k = 0; k < 4; k++) { const a = (45 + 90 * k) * D2R; s.holes.push(holeAt(P.pcb.holeR * Math.cos(a), P.pcb.holeR * Math.sin(a), P.pcb.hole / 2)); }
    return s;
  };
  const holePos = [0, 1, 2, 3].map((k) => [P.pcb.holeR * Math.cos((45 + 90 * k) * D2R), P.pcb.holeR * Math.sin((45 + 90 * k) * D2R)]);

  // 元件規格：[種類, x, y, sx, sy, sz, 旋轉(°)]；僅為示意佔位，非實際佈局
  const COMP = {
    l1: [['qfp', -38, 10, 10, 10, 1.4], ['can', -12, -30, 16, 17, 2.6], ['can', -40, -16, 9.7, 10.1, 2.4], ['ic', -9, 29, 3, 3, 1],
      ['ic', 6, 25, 3, 2.5, 0.9], ['ic', -16, -41, 5, 4, 1.2], ['term', -49, 27, 5, 8, 7], ['term', -49, -27, 5, 8, 7], ['ic', -26, 40, 4, 5, 1.2]],
    l2: [['ind', -36, 14, 7, 7, 4], ['ind', -36, -16, 7, 7, 4], ['ic', -12, 30, 5, 4, 1.2], ['ic', 4, -28, 3, 3, 1], ['cap', -45, 0, 6, 6, 5.5],
      ['cap', -22, -38, 6, 6, 5.5], ['conn', 29, 22, 6, 4, 4.5], ['conn', 29, -22, 6, 4, 4.5], ['ic', -4, 42, 4, 4, 1.2], ['res', -20, 24, 6, 3, 1]],
    l3: [['qfp', -38, 10, 10, 10, 1.4], ['ic', -40, -16, 5, 3, 1], ['sd', -14, -31, 15, 14, 2], ['ic', -10, 30, 5, 3, 1], ['ic', 6, 25, 3, 4.5, 1],
      ['ic', -24, 41, 3, 5, 1], ['ic', -4, -44, 3, 3, 1], ['term', -49, 27, 5, 8, 7], ['term', -49, -27, 5, 8, 7]],
    l4: [['can', -38, 4, 24, 14, 2.6], ['ic', -14, 30, 3, 3, 1], ['ic', -2, -28, 3, 3, 1], ['ufl', -50, 18, 3, 3, 2], ['ufl', -50, -18, 3, 3, 2],
      ['ic', -24, -36, 4, 3, 1.1], ['xtal', -20, 40, 3.2, 2.5, 0.9]],
  };

  const connCells = { z: P.pcb.gap };
  LAYERS.forEach((L, i) => {
    const g = new THREE.Group(); const z0 = P.pcb.z[i], zt = PCB_TOP[i];
    const tx = makePCBTextures({
      base: L.color, trace: L.trace, accent: L.accent, seed: L.seed,
      silk: [
        { text: L.silk, x: 540, y: 150, size: 54, bold: true }, { text: L.sub, x: 400, y: 905, size: 26 },
        { text: '2027RTC AVBAY v0.12', x: 130, y: 540, size: 26, rot: -90 }, { text: 'CONCEPT / NOT FOR FLIGHT', x: 360, y: 960, size: 22 },
      ],
    });
    const mat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: tx.map, emissive: new THREE.Color(L.accent), emissiveMap: tx.emissiveMap, emissiveIntensity: 0.55, roughness: 0.46, roughnessMap: tx.roughnessMap, clearcoat: 0.35, clearcoatRoughness: 0.35 });
    g.add(mesh(ext(boardShape(), z0, zt, 40), mat, 'pcb'));
    // 元件
    const rand = rng(100 + i);
    for (const [kind, x, y, sx, sy, sz] of COMP[L.id]) {
      const cx = x, cy = y, cz = zt + sz / 2;
      if (kind === 'can') { g.add(mesh(box(sx, sy, sz, cx, cy, cz), M.can)); g.add(mesh(box(sx - 1, sy - 1, 0.2, cx, cy, zt + sz + 0.1), M.steel)); }
      else if (kind === 'qfp') {
        g.add(mesh(box(sx, sy, sz, cx, cy, cz), M.chip));
        g.add(mesh(box(sx + 1.6, sy + 1.6, 0.25, cx, cy, zt + 0.5), M.nickel));
        g.add(mesh(cyl(0.6, 0.1, cx - sx / 2 + 1.2, cy + sy / 2 - 1.2, zt + sz, 12), M.white));
      } else if (kind === 'term') { g.add(mesh(box(sx, sy, sz, cx, cy, cz), M.greenTerm)); for (let k = 0; k < 2; k++) g.add(mesh(cyl(1.4, 0.3, cx, cy - 2 + 4 * k, zt + sz, 16), M.steel)); }
      else if (kind === 'ind') { g.add(mesh(box(sx, sy, sz, cx, cy, cz), M.anodBlack)); g.add(mesh(box(sx - 1, sy - 1, 0.1, cx, cy, zt + sz + 0.05), M.steel)); }
      else if (kind === 'cap') g.add(mesh(cyl(sx / 2, sz, cx, cy, zt, 24), M.can));
      else if (kind === 'conn') g.add(mesh(box(sx, sy, sz, cx, cy, cz), M.white));
      else if (kind === 'sd') { g.add(mesh(box(sx, sy, sz, cx, cy, cz), M.can)); g.add(mesh(box(sx - 3, 1.5, 0.3, cx, cy + sy / 2, cz), M.black)); }
      else if (kind === 'ufl') g.add(mesh(cyl(1.5, sz, cx, cy, zt, 16), M.gold));
      else if (kind === 'xtal') g.add(mesh(box(sx, sy, sz, cx, cy, cz), M.steel));
      else g.add(mesh(box(sx, sy, sz, cx, cy, cz), M.chip));
    }
    // 被動元件（InstancedMesh）
    const used = COMP[L.id].map(([, x, y, sx, sy]) => [x, y, sx / 2 + 1.5, sy / 2 + 1.5]);
    const spots = [];
    for (let t = 0; t < 4000 && spots.length < 150; t++) {
      const x = (rand() - 0.5) * 108, y = (rand() - 0.5) * 108;
      if (Math.hypot(x, y) > 51) continue;
      if (x > -27.5 && Math.abs(y) < 18.5) continue;
      if (holePos.some(([hx, hy]) => Math.hypot(x - hx, y - hy) < 5)) continue;
      if (Math.abs(x - 13) < 18 && Math.abs(Math.abs(y) - 36) < 5) continue;
      if (used.some(([ux, uy, hx, hy]) => Math.abs(x - ux) < hx + 1 && Math.abs(y - uy) < hy + 1)) continue;
      if (spots.some(([sx, sy]) => Math.abs(sx - x) < 2.6 && Math.abs(sy - y) < 2.2)) continue;
      spots.push([x, y, rand() < 0.5 ? 0 : Math.PI / 2, rand()]);
    }
    const inst = new THREE.InstancedMesh(new THREE.BoxGeometry(1.6, 0.8, 0.5), M.passive, spots.length);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    spots.forEach(([x, y, r, k], n) => { q.setFromAxisAngle(new THREE.Vector3(0, 0, 1), r); m4.compose(new THREE.Vector3(x, y, zt + 0.25), q, new THREE.Vector3(1 + k * 0.4, 1, 1)); inst.setMatrixAt(n, m4); });
    inst.castShadow = true; g.add(inst);
    // 層間接頭（本板上方）：主系統臂 2×20（+Y）、備援臂 2×10（−Y）
    if (i < 3) {
      const h = P.pcb.gap;
      g.add(mesh(box(31, 6, h, 13, 36, zt + h / 2), M.black, 'conn-2x20'));
      g.add(mesh(box(18.3, 6, h, 13, -36, zt + h / 2), M.black, 'conn-2x10'));
      for (const [y, len] of [[36, 29], [-36, 16.3]]) { g.add(mesh(box(len, 0.6, 0.5, 13, y - 1.6, zt + h - 0.3), M.gold)); g.add(mesh(box(len, 0.6, 0.5, 13, y + 1.6, zt + h - 0.3), M.gold)); }
    }
    // 板下間隔柱（L1 底下是 10 mm 的基座柱，其餘為 11.81 mm 板間柱）
    const sLen = i === 0 ? 10 : P.pcb.gap, sz0 = i === 0 ? 6 : z0 - P.pcb.gap;
    for (const [hx, hy] of holePos) g.add(mesh(hexGeo(2.9, sLen, hx, hy, sz0), M.brass, 'spacer'));
    part(L.id, L.name, g, { explode: [0, 0, [8, 46, 84, 122][i]], focus: [0, 0, z0 + 1], radius: 62, accent: L.accent });
  });

  /* ---------- 脊柱：基座、電池槽、隔板 ---------- */
  {
    const g = new THREE.Group(); const T = P.tray, h = T.half, w = T.wall;
    const s = new THREE.Shape(); const [xa, xb] = T.x;
    s.moveTo(xb, h); s.lineTo(xa + 5, h); s.absarc(xa + 5, h - 5, 5, Math.PI / 2, Math.PI, false);
    s.lineTo(xa, -h + 5); s.absarc(xa + 5, -h + 5, 5, Math.PI, Math.PI * 1.5, false);
    s.lineTo(xb, -h); s.lineTo(xb, -h + w); s.lineTo(xa + w, -h + w); s.lineTo(xa + w, h - w); s.lineTo(xb, h - w); s.closePath();
    g.add(mesh(ext(s, 10, T.z[1], 24), M.printed, 'tray'));
    // 基座 51 × 44 × 4，M4 螺絲鎖在艙壁板
    g.add(mesh(ext(shapeOf(rrPts(25.5, 22, 4, 6).map((p) => new THREE.Vector2(p.x - 1.5, p.y))), 6, 10), M.printed, 'base'));
    for (const [x, y] of [[-21, 17.5], [-21, -17.5], [18, 17.5], [18, -17.5]]) { g.add(mesh(cyl(3.4, 2.4, x, y, 10, 20), M.steel)); g.add(mesh(cyl(1.5, 0.5, x, y, 12.2, 6), M.black)); }
    // 兩片電池隔板
    for (const z of [78, 82.4]) g.add(mesh(box(41.6, 22, 1.6, -1.5, 0, z + 0.8), M.printedLight, 'divider'));
    // 側蓋螺絲凸耳（脊柱外側）
    for (const z of [23.5, 63.7, 96, 135]) for (const sy of [-1, 1]) g.add(mesh(box(8, 6, 8, 16.5, sy * 17, z), M.printed, 'ear'));
    part('tray', '中央脊柱 · 電池槽', g, { focus: [-1.5, 0, 80], radius: 90, accent: '#8fa3bd' });
  }

  /* ---------- 電池：下層一對給備援、上層一對給主系統（DEC-007） ---------- */
  const cellPair = (id, name, z0, accent) => {
    const g = new THREE.Group();
    for (const x of P.cell.x) {
      const geo = new THREE.CylinderGeometry(P.cell.d / 2, P.cell.d / 2, P.cell.len, 40); geo.rotateX(Math.PI / 2); geo.rotateZ(Math.PI / 2); // 讓貼圖 u 沿圓周
      geo.rotateZ(-Math.PI / 2); geo.translate(x, 0, z0 + P.cell.len / 2);
      g.add(mesh(geo, M.cell, 'cell'));
      g.add(mesh(cyl(P.cell.d / 2 - 0.4, 0.5, x, 0, z0 + P.cell.len, 40), M.cellEnd)); // 正極端
      g.add(mesh(cyl(P.cell.d / 2 - 0.4, 0.4, x, 0, z0 - 0.4, 40), M.cellEnd));
      g.add(mesh(cyl(3.2, 0.7, x, 0, z0 + P.cell.len + 0.5, 20), M.cellEnd));
    }
    // 鎳片與導線（概念：每對點焊成一體，串並聯未定）
    g.add(mesh(box(26, 6, 0.4, 0, 0, z0 + P.cell.len + 1.0), M.nickel)); g.add(mesh(box(26, 6, 0.4, 0, 0, z0 - 0.8), M.nickel));
    const wire = (mat, y, z1, dz) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([
      new THREE.Vector3(10, y, z1), new THREE.Vector3(24, y, z1 + dz * 0.2), new THREE.Vector3(36, y + (y > 0 ? 4 : -4), z1 + dz), new THREE.Vector3(40, y * 1.6, z1 + dz * 1.5)]), 24, 0.9, 8), mat);
    if (id === 'cellsB') { g.add(wire(M.wireRed, 2, z0 + 3, 4)); g.add(wire(M.wireBlack, -2, z0 + 3, 4)); }
    else { g.add(wire(M.wireRed, 2, 86, 4)); g.add(wire(M.wireBlack, -2, 86, 4)); }
    part(id, name, g, { focus: [0, 0, z0 + 32], radius: 58, accent });
  };
  cellPair('cellsB', '備援電池對（下層）', P.cell.zLow, '#ffa94d');
  cellPair('cellsM', '主系統電池對（上層）', P.cell.zHigh, '#4da3ff');

  /* ---------- 電池槽側蓋 ---------- */
  {
    const g = new THREE.Group(); const hh = 14;
    const s = new THREE.Shape(); // (z, y)
    s.moveTo(10.5, -hh); s.lineTo(155.5, -hh); s.lineTo(155.5, hh); s.lineTo(10.5, hh); s.closePath();
    const rows = [23.5, 63.7, 96, 135];
    // 耳片（外伸 6、高 8），螺絲孔 3.4
    const cover = ext(s, 0, 1); cover.dispose();
    const shape = new THREE.Shape();
    shape.moveTo(10.5, -hh);
    for (const z of rows) { shape.lineTo(z - 4, -hh); shape.lineTo(z - 4, -hh - 6); shape.lineTo(z + 4, -hh - 6); shape.lineTo(z + 4, -hh); }
    shape.lineTo(155.5, -hh); shape.lineTo(155.5, hh);
    for (const z of [...rows].reverse()) { shape.lineTo(z + 4, hh); shape.lineTo(z + 4, hh + 6); shape.lineTo(z - 4, hh + 6); shape.lineTo(z - 4, hh); }
    shape.lineTo(10.5, hh); shape.closePath();
    for (const z of rows) for (const sy of [-1, 1]) shape.holes.push(holeAt(z, sy * 17, 1.7));
    // 底邊缺口 8 × 6（備援電池線），z 83–89 開口 8 × 6（主電池線）
    shape.holes.push((() => { const p = new THREE.Path(); p.moveTo(83, -4); p.lineTo(83, 4); p.lineTo(89, 4); p.lineTo(89, -4); p.closePath(); return p; })());
    g.add(mesh(extX(shape, 20.5, 23.5), M.petgOrange, 'cover'));
    for (const z of rows) for (const sy of [-1, 1]) { g.add(mesh(cylX(2.8, 1.4, 23.5, sy * 17, z, 6), M.steel, 'screw')); }
    part('cover', '電池槽側蓋', g, { explode: [90, 0, 0], focus: [22, 0, 80], radius: 90, accent: '#ff9d4d' });
  }

  /* ---------- 設備艙 ---------- */
  const bayGroup = new THREE.Group();
  const bay = part('bay', '設備艙（列印）', bayGroup, { explode: [0, 0, 160], focus: [0, 0, 190], radius: 110, accent: '#8fa3bd' });
  {
    const B = P.bay, [hx, hy] = B.half, r = B.r;
    const outer = rrPts(hx, hy, r, 10), inner = rrPts(hx - B.wall, hy - B.wall, r - B.wall, 10);
    const ring = () => { const s = shapeOf(outer.map((p) => p.clone())); s.holes.push(new THREE.Path(inner.map((p) => p.clone()).reverse())); return s; };
    bayGroup.add(mesh(ext(shapeOf(outer.map((p) => p.clone())), B.z[0], B.z[0] + 4), M.printed, 'bay-floor'));
    bayGroup.add(mesh(ext(ring(), B.openZ[1], B.z[1]), M.printed, 'bay-top-ring'));
    // C 形牆：+X 面開口（寬 68）。輪廓以解析式弧線建立。
    const c = B.openHalf;
    const arc = (cx, cy, rr, a0, a1, n = 10) => { const out = []; for (let i = 0; i <= n; i++) { const a = (a0 + ((a1 - a0) * i) / n) * D2R; out.push(new THREE.Vector2(cx + rr * Math.cos(a), cy + rr * Math.sin(a))); } return out; };
    const cx0 = hx - r, cy0 = hy - r;                      // 角圓心 (±20, ±30)
    const ro = r, ri = r - B.wall;                          // 外 R10、內 R6
    const ao = Math.asin((c - cy0) / ro) / D2R, ai = Math.asin((c - cy0) / ri) / D2R;
    const outerC = [...arc(cx0, cy0, ro, ao, 90), ...arc(-cx0, cy0, ro, 90, 180), ...arc(-cx0, -cy0, ro, 180, 270), ...arc(cx0, -cy0, ro, 270, 360 - ao)];
    const innerC = [...arc(cx0, -cy0, ri, 360 - ai, 270), ...arc(-cx0, -cy0, ri, 270, 180), ...arc(-cx0, cy0, ri, 180, 90), ...arc(cx0, cy0, ri, 90, ai)];
    bayGroup.add(mesh(ext(shapeOf([...outerC, ...innerC]), B.openZ[0], B.openZ[1]), M.printed, 'bay-wall'));
    // 安裝凸台：±Y 面各 8 個、−X 面 4 個（自製 GPS 板用）
    const bossG = [];
    for (const sy of [-1, 1]) for (const x of [-12.5, 12.5]) for (const z of [130, 170, 210, 250]) bossG.push(cylY(3, sy * 3, x, sy * hy, z, 20));
    for (const y of [-12, 12]) for (const z of [228, 261]) { const g = new THREE.CylinderGeometry(3, 3, 3, 20); g.rotateZ(Math.PI / 2); g.translate(-hx - 1.5, y, z); bossG.push(g); }
    bayGroup.add(mesh(merge(bossG), M.printed, 'bosses'));
    // 束線柱
    const posts = [];
    for (const sy of [-1, 1]) for (const z of [135, 175, 215, 250]) for (const dx of [-3.25, 3.25]) posts.push(box(2.5, 6, 8, 10 + dx, sy * (hy + 3), z));
    bayGroup.add(mesh(merge(posts), M.printed, 'cable-posts'));
    // 923 MHz 天線支架（−Y 面），中間直立孔 6.5
    const bs = shapeOf([new THREE.Vector2(-7, -hy + 1), new THREE.Vector2(3, -hy + 1), new THREE.Vector2(3, -hy - 10), new THREE.Vector2(-7, -hy - 10)]);
    bs.holes.push(holeAt(-2, -45, 3.25));
    bayGroup.add(mesh(ext(bs, 242, 250), M.printed, 'ant-bracket'));
    // 落海備用天線座：+Y 面墊座 d12 h2
    bayGroup.add(mesh(cylY(6, 2, -2, hy, 125, 32), M.printed, 'recovery-pad'));
    // 內部 M3 固定件（示意）：追蹤器托架兩條軌
    bayGroup.add(mesh(box(2, 50, 3, -19, 0, 160), M.printedLight, 'tracker-rail'));
    bayGroup.add(mesh(box(2, 50, 3, 19, 0, 160), M.printedLight, 'tracker-rail'));
  }

  /* ---------- 公版 GPS 追蹤器（Rocket Beacon，佔位） ---------- */
  {
    const g = new THREE.Group(); const z0 = P.tracker.z0;
    const zc = z0 + 53;
    g.add(mesh(box(1.6, 57, 106, -5.8, 0, zc), M.pcbBlue, 'trk-board'));
    // 背面（−X，11）：直角 SMA、XT30
    g.add(mesh(box(8, 8, 8, -10.5, 0, z0 + 8), M.black)); g.add(mesh(cylX(3.2, 5, -16, 0, z0 + 8, 16), M.gold));
    g.add(mesh(box(8, 12, 7, -10, 20, z0 + 20), M.can));
    // 正面（+X，23）：18650 電池座、LoRa、GPS、MCU
    const cell = new THREE.CylinderGeometry(9.25, 9.25, 70, 28); cell.rotateX(Math.PI / 2); cell.translate(6.8, -10, z0 + 42);
    g.add(mesh(cell, M.cell, 'trk-cell'));
    g.add(mesh(box(8, 18, 18, -1, 15, z0 + 85), M.can)); g.add(mesh(box(6, 15, 15, -2, -14, z0 + 88), M.chip)); g.add(mesh(box(7, 10, 10, 0, 17, z0 + 62), M.can));
    part('tracker', '公版 GPS 追蹤器（佔位）', g, { parent: bayGroup, explode: [78, 0, 0], focus: [0, 0, 210], radius: 70, accent: '#6dff9a' });
  }

  /* ---------- 自製 GPS 板（−X 面） ---------- */
  {
    const g = new THREE.Group();
    g.add(mesh(box(1.6, 30, 45, -34.1, 0, 244.5), M.pcbBlue, 'gps-board'));
    g.add(mesh(box(5, 10, 10, -37, -2, 252), M.can)); g.add(mesh(box(2, 8, 8, -35.2, 6, 236), M.chip));
    for (const y of [-12, 12]) for (const z of [228, 261]) g.add(mesh(cylX(1.3, 3, -36, y, z, 10), M.steel));
    part('gps', '自製 GPS 板', g, { parent: bayGroup, focus: [-36, 0, 245], radius: 55, accent: '#6dff9a' });
  }

  /* ---------- 頂蓋與頂面天線 ---------- */
  const capGroup = new THREE.Group();
  part('cap', '設備艙頂蓋', capGroup, { parent: bayGroup, explode: [0, 0, 42], focus: [0, 0, 276], radius: 55, accent: '#8fa3bd' });
  {
    const lip = shapeOf(rrPts(25.7, 35.7, 5.7, 8));
    capGroup.add(mesh(ext(lip, 269, 272), M.printedLight, 'cap-lip'));
    const plate = shapeOf(rrPts(30, 40, 10, 10));
    plate.holes.push(holeAt(0, 0, 3.25), holeAt(14, 14, 3.25), holeAt(0, 38, 1.35), holeAt(0, -38, 1.35));
    capGroup.add(mesh(ext(plate, 272, 276), M.printedLight, 'cap-plate'));
    for (const y of [-38, 38]) capGroup.add(mesh(cyl(2.6, 1.4, 0, y, 276, 20), M.steel, 'cap-screw'));
  }
  const smaBase = (x, y, z0, h) => {
    const g = new THREE.Group();
    g.add(mesh(hexGeo(4.6, 2.2, x, y, z0), M.steel)); g.add(mesh(cyl(3.9, h - 2.2, x, y, z0 + 2.2, 28), M.gold));
    g.add(mesh(cyl(1.6, 0.4, x, y, z0 + h, 12), M.white)); return g;
  };
  const whip = (len, ringColor, phase) => { // 以 z = 0 為底部的軟質天線
    const g = new THREE.Group();
    const prof = [[0, 0], [3.1, 0], [3.1, 4], [3.0, 5], [2.9, len - 4]]; for (let a = 0; a <= 6; a++) { const t = (a / 6) * (Math.PI / 2); prof.push([2.8 * Math.cos(t), len - 4 + 4 * Math.sin(t)]); }
    const body = mesh(lathe(prof), M.rubber.clone(), 'whip'); g.add(body);
    patchSway(body.material, len, phase);
    const band = mesh(lathe([[3.18, 8], [3.18, 11]]), new THREE.MeshStandardMaterial({ color: ringColor, emissive: ringColor, emissiveIntensity: 0.9, roughness: 0.4 }), 'band'); g.add(band);
    patchSway(band.material, len, phase);
    return g;
  };
  { // 433 MHz（備援）
    const g = new THREE.Group();
    g.add(smaBase(0, 0, 276, 10));
    const w = whip(150, 0xffa94d, 0.0); w.position.set(0, 0, 286); g.add(w);
    part('ant433', '433 MHz 備援遙測天線', g, { parent: capGroup, focus: [0, 0, 330], radius: 140, accent: '#ffa94d' });
  }
  { // 追蹤器 LoRa
    const g = new THREE.Group();
    g.add(smaBase(14, 14, 276, 10));
    const w = whip(80, 0x6dff9a, 1.9); w.position.set(14, 14, 286); g.add(w);
    part('antTrk', '追蹤器 LoRa 天線（公版）', g, { parent: capGroup, focus: [14, 14, 326], radius: 80, accent: '#6dff9a' });
  }
  { // GNSS 陶瓷貼片
    const g = new THREE.Group();
    g.add(mesh(box(25, 25, 4, -17.5, 0, 278), M.ceramic, 'patch'));
    g.add(mesh(box(21.5, 21.5, 0.25, -17.5, 0, 280.1), M.silverFoil, 'patch-top'));
    g.add(mesh(cyl(0.7, 0.3, -15.5, 3, 280.2, 12), M.black));
    part('gnss', 'GNSS 陶瓷貼片天線（自製）', g, { parent: capGroup, focus: [-17.5, 0, 280], radius: 40, accent: '#6dff9a' });
  }
  { // 923 MHz（主系統）掛在 −Y 面支架，往下垂
    const g = new THREE.Group();
    g.add(smaBase(-2, -45, 232, 10));
    const w = whip(80, 0x4da3ff, 3.4); w.rotation.x = Math.PI; w.position.set(-2, -45, 232); g.add(w); // 向下
    part('ant923', '923 MHz 主遙測天線', g, { parent: bayGroup, focus: [-2, -45, 195], radius: 75, accent: '#4da3ff' });
  }
  { // 落海備用天線：螺旋短天線，沿 +Y
    const g = new THREE.Group(); const hy = P.bay.half[1];
    g.add(mesh(cylY(4, 6, -2, hy + 2, 125, 24), M.gold)); g.add(mesh(cylY(4.6, 1.6, -2, hy + 2, 125, 6), M.steel));
    const pts = []; for (let i = 0; i <= 160; i++) { const t = i / 160, a = t * Math.PI * 2 * 7; pts.push(new THREE.Vector3(-2 + 4.3 * Math.cos(a), hy + 8 + 18 * t, 125 + 4.3 * Math.sin(a))); }
    g.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 400, 0.7, 8), M.gold, 'helix'));
    g.add(mesh(new THREE.SphereGeometry(1.1, 12, 12).translate(-2, hy + 26, 125), M.gold));
    g.add(mesh(cylY(0.8, 18, -2, hy + 8, 125, 10), M.gold));
    part('antRec', '落海備用天線（螺旋）', g, { parent: bayGroup, focus: [-2, 55, 125], radius: 40, accent: '#ff5c7a' });
  }

  finalize();
  return { root, parts, layers: LAYERS };
}
