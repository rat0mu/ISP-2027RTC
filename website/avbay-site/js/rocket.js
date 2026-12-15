// 全箭檢視：溯芎 v1 箭體 + avbay v0.12（SOLIDWORKS 匯出的 assets/rocket.json）
// 結構模式：點選零件、透視、爆炸圖。開傘流程：一條連續時間軸，從點火播到著地。
// 座標：公尺；箭軸為 +Y，噴嘴在 0、鼻尖約 2.42。流程中高度以 1 m 實際高度 = 0.01 單位壓縮顯示。
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const $ = (s, r = document) => r.querySelector(s);
const ov = $('#rk'), canvas = $('#rk-gl'), stage = $('#rk-stage');
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
const back = (t) => { t = clamp(t, 0, 1); const c = 1.6; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/* ------------------------------------------------------------------ 零件說明 */
const G = { nose: '鼻錐', av: '航電艙', rec: '回收（示意）', body: '箭身' };
const PARTS = {
  NOSE_v2_a: { n: '鼻錐錐體 A', g: G.nose, c: 0xf2f2f0, shell: true, d: '鼻錐錐體分成兩半列印後對合。鼻錐總長 480、外徑約 149.6（結構組 NOSE_v2）。' },
  NOSE_v2_b: { n: '鼻錐錐體 B', g: G.nose, c: 0xe6e6e3, shell: true, d: '與錐體 A 對合。' },
  NOSE_v2_shoulder: { n: '鼻錐肩部', g: G.nose, c: 0xd9d9d5, shell: true, d: '外徑 140、內徑 134、長 100。下段 80 插進上段箭身，是鼻錐與箭身之間唯一的分離面。原本在肩部與錐體之間的實心圓盤已刪除，讓航電艙穿過。' },
  '上段箭身v1': { n: '上段箭身', g: G.body, c: 0xf4f4f2, shell: true, d: '長 900、外徑 148。內部是回收艙：減速傘、束帶綁住的主傘與吊繩。' },
  '下段箭身v1': { n: '下段箭身', g: G.body, c: 0xe8e8e5, shell: true, d: '長 1140，裝發動機與尾翼。發動機由大會提供，不在本模型中。' },
  '尾翼v1': { n: '尾翼', g: G.body, c: 0x2b2b2b, d: '尾翼組。' },
  '上定心鎖固環_v1': { n: '發動機上定心環', g: G.body, c: 0x7a6a50, d: '依名稱與位置判斷為發動機上定心環。' },
  '定心鎖固環_v1': { n: '發動機下定心環', g: G.body, c: 0x7a6a50, d: '依名稱與位置判斷為發動機下定心環。' },
  avbay_v0_12_bulkhead: { n: '鋁製艙壁板與吊環', g: G.av, c: 0xb8bcc2, metal: true, d: '以 6 個凸耳的旋轉卡扣鎖在鼻錐肩部。底面一體的吊環綁鼻錐側吊繩，兩顆分離火藥裝在底面。' },
  avbay_v0_12_spine: { n: '中央脊柱與設備艙', g: G.av, c: 0x3d4046, d: '3D 列印。下段電池槽，上段中空設備艙，外側面裝高度計、GPS 板與天線支架。' },
  avbay_v0_12_cap: { n: '設備艙頂蓋', g: G.av, c: 0x50545a, d: '可拆頂蓋，裝頂部天線與 GPS 貼片。' },
  avbay_v0_12_pcb_outline: { n: '電路板', g: G.av, c: 0x1f6f42, d: 'CAD v0.12 的馬蹄形板佔位（直徑 110）。實際分層以本頁航電艙視圖為準。' },
  avbay_v0_12_rod_m3: { n: 'M3 貫穿螺桿', g: G.av, c: 0x9aa0a8, metal: true, d: '串起電路板堆疊。' },
  avbay_v0_12_spacer_m3_10: { n: '底層間隔柱', g: G.av, c: 0xc9a34a, metal: true, d: '艙壁板與第一片板之間。' },
  avbay_v0_12_spacer_m3_stack: { n: '板間間隔柱', g: G.av, c: 0xc9a34a, metal: true, d: '長 11.81，等於板對板接頭插合高度。' },
  avbay_v0_12_nut_m3: { n: 'M3 螺帽', g: G.av, c: 0x9aa0a8, metal: true, d: '壓緊電路板堆疊。' },
  avbay_v0_12_stack_connector_2x20: { n: '板對板接頭 2×20', g: G.av, c: 0x111111, d: 'Samtec SFM／TFM 佔位。' },
  avbay_v0_12_stack_connector_2x10: { n: '板對板接頭 2×10', g: G.av, c: 0x111111, d: 'Samtec SFM／TFM 佔位。' },
  avbay_v0_12_cell_18650: { n: '18650 電池', g: G.av, c: 0x2f6fd6, d: '直立放在脊柱電池槽內。' },
  avbay_v0_12_cell_cover: { n: '電池槽側蓋', g: G.av, c: 0xd9822b, d: '螺絲固定的側蓋。' },
  avbay_v0_12_tracker: { n: '公版 GPS 追蹤器', g: G.av, c: 0x222222, d: '大會 Rocket Beacon 佔位。' },
  avbay_v0_12_gps_board: { n: '自製 GPS 板', g: G.av, c: 0x1f6f42, d: '鎖在設備艙側面。' },
  avbay_v0_12_altimeter: { n: '商用高度計', g: G.av, c: 0x2a6f9e, d: '獨立電池與點火電路。開傘方案中點割繩器 A，自製航電點割繩器 B。' },
  avbay_v0_12_alt_battery: { n: '高度計電池', g: G.av, c: 0x333333, d: '估計佔位。' },
  avbay_v0_12_alt_battery_cover: { n: '高度計電池盒擋板', g: G.av, c: 0xd9822b, d: '外側裝電源開關。' },
  avbay_v0_12_alt_switch: { n: '高度計電源開關', g: G.av, c: 0xb03030, d: '需在鼻錐壁開孔操作，孔位未定。' },
  avbay_v0_12_sma_base: { n: 'SMA 座', g: G.av, c: 0xc9a34a, metal: true, d: '天線接頭。' },
  avbay_v0_12_ant_433: { n: '433 MHz 天線', g: G.av, c: 0x111111, d: '備援遙測軟質天線。' },
  avbay_v0_12_ant_920: { n: '主遙測天線', g: G.av, c: 0x111111, d: '掛在設備艙側面。' },
  avbay_v0_12_ant_tracker: { n: '追蹤器天線', g: G.av, c: 0x111111, d: '追蹤器自帶 LoRa 天線。' },
  avbay_v0_12_gnss_patch: { n: 'GPS 貼片天線', g: G.av, c: 0xcfc6a8, d: '朝上。' },
  avbay_v0_12_ant_recovery: { n: '落海備用天線', g: G.av, c: 0x111111, d: '鼻錐落海橫躺時朝上。' },
  avbay_v0_12_sma_recovery: { n: '落海天線 SMA 座', g: G.av, c: 0xc9a34a, metal: true, d: '穿過設備艙側牆。' },
  avbay_v0_12_nose_lock: { n: '鼻錐卡扣', g: G.av, c: 0x6b4a2b, d: '座環、卡榫與止擋，列印在鼻錐肩部內；艙壁板放入後轉 25.2° 鎖定。' },
  avbay_v0_12_nose_lock_key: { n: '防鬆鍵', g: G.av, c: 0x777777, d: '鎖定後放進卡榫缺口。' },
  avbay_v0_12_nose_gasket: { n: '墊片', g: G.av, c: 0x222222, d: '擋彈射燃氣。' },
  avbay_v0_12_nose_centering_ring: { n: '上段定心環', g: G.av, c: 0x6b4a2b, d: '圍住設備艙頂部。' },
  sch_charge: { n: '分離火藥 ×2', g: G.rec, c: 0xf08a24, d: '裝在艙壁板底面，不跨分離面。頂點時主系統先點，備援延遲 1–2 s 點第二顆。' },
  sch_drogue: { n: '減速傘', g: G.rec, c: 0xe2541e, d: '放在回收艙最上方，鼻錐被推開後最先出艙，接在鼻錐側吊環附近。下降約 20–30 m/s（估計）。' },
  sch_main: { n: '主傘束與割繩器 A／B', g: G.rec, c: 0xefe9da, d: '主傘用束帶繩圈綁住，和減速傘一起出艙；約 400 m 時割繩器切斷繩圈放出主傘。A 由商用高度計點，B 由自製航電點，任一切斷即可。導線沿短吊繩從鼻錐拉過來，不跨分離面。' },
  sch_cord: { n: '吊繩', g: G.rec, c: 0x9b9b9b, d: '連接箭身與鼻錐，主傘綁在靠近鼻錐那一端（建議 1 m 內）。' },
};
const stemOf = (path) => path.split('/').pop().replace(/-\d+$/, '');

/* ------------------------------------------------------------------ 流程時間軸 */
const T_END = 38;
const PHASES = [
  { a: 0, n: '發射台', d: '組裝完成。回收艙由上往下：減速傘、束帶綁住的主傘（帶割繩器 A／B）、吊繩；分離火藥在航電艙艙壁板底面。' },
  { a: 1.5, n: '點火、上升', d: '發動機燃燒約 3 秒後滑行，箭體逐漸傾斜。航電判斷點火、燃燒結束與頂點。' },
  { a: 10, n: '頂點', d: '速度接近零。主系統判定頂點後點分離火藥，備援延遲 1–2 s 點第二顆。' },
  { a: 10.4, n: '鼻錐彈出', d: '鼻錐連同航電艙從唯一的分離面被推開，減速傘最先出艙；主傘仍被束帶綁住，掛在靠近鼻錐的吊繩上。' },
  { a: 11.2, n: '減速傘張開', d: '減速傘張開，鼻錐與箭身轉為掛在吊繩上。' },
  { a: 15.5, n: '減速傘下降', d: '約 25 m/s 下降（估計）。割繩器導線沿短吊繩接到主傘束，航電持續回報割繩器導通。' },
  { a: 24, n: '割繩', d: '約 400 m：商用高度計點割繩器 A、自製航電點割繩器 B，任一切斷束帶繩圈就放出主傘。' },
  { a: 24.4, n: '主傘張開', d: '主傘從束中展開，承接開傘衝擊。' },
  { a: 27, n: '主傘下降', d: '約 6 m/s 下降（估計）至地面或海面。' },
  { a: 34, n: '著地', d: '箭身著地傾倒，主傘落下。數值為估計，實際依 OpenRocket／RocketPy 模擬與比賽規則決定。' },
];
const MARKS = [[1.5, '點火'], [10.4, '彈出'], [24, '割繩'], [34, '著地']];
const lerpTable = (tab, a) => { for (let i = 1; i < tab.length; i++) if (a <= tab[i][0]) { const [a0, v0] = tab[i - 1], [a1, v1] = tab[i]; return v0 + (v1 - v0) * (a - a0) / (a1 - a0); } return tab[tab.length - 1][1]; };
const MISSION_T = [[0, -1.5], [1.5, 0], [10, 25], [12.5, 30], [24, 148], [26, 152], [34, 215], [38, 219]];
function altitude(a) {
  if (a < 2) return 0;
  if (a < 10) return 3400 * (1 - Math.pow(1 - (a - 2) / 8, 2.2));
  if (a < 12.5) return 3400 - 70 * sstep(10, 12.5, a);
  if (a < 24) return 3330 + (400 - 3330) * (a - 12.5) / 11.5;
  if (a < 26) return 400 - 10 * (a - 24) / 2;
  if (a < 34) return 390 * (1 - (a - 26) / 8);
  return 0;
}
const K = 0.01; // 顯示用高度壓縮

/* ------------------------------------------------------------------ 模型讀取（assets/rocket.json：每個零件的頂點、法向量與索引，base64） */
const b64 = (s) => { const bin = atob(s), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return u.buffer; };
function parseModel(text) {
  return JSON.parse(text).parts.map((p) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(b64(p.pos)), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(b64(p.nor)), 3));
    g.setIndex(new THREE.BufferAttribute(p.i32 ? new Uint32Array(b64(p.idx)) : new Uint16Array(b64(p.idx)), 1));
    return { path: p.path, geo: g };
  });
}

async function fetchModel(onProgress) {
  const res = await fetch('assets/rocket.json');
  if (!res.ok) throw new Error('assets/rocket.json ' + res.status);
  const total = +res.headers.get('Content-Length') || 2200000;
  if (!res.body || !res.body.getReader) return res.text();
  const reader = res.body.getReader(), chunks = []; let got = 0;
  for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); got += value.length; onProgress(got, Math.max(got, total)); }
  const out = new Uint8Array(got); let o = 0; for (const c of chunks) { out.set(c, o); o += c.length; }
  return new TextDecoder().decode(out);
}

/* ------------------------------------------------------------------ 檢視切換 */
// 首頁是全箭；#avbay 切到航電艙詳細檢視（js/main.js），#rocket-flow 直接開啟開傘流程。
const rocketView = $('#rocket-view'), avView = $('#avbay-view');
let view = null, rafOn = false, pendingMode = 'struct';
function startLoop() { if (!rafOn && view && !rocketView.hidden) { rafOn = true; requestAnimationFrame(view.frame); } }
function route() {
  const av = location.hash === '#avbay';
  rocketView.hidden = av; avView.hidden = !av;
  document.body.classList.toggle('view-avbay', av);
  document.title = av ? '航電艙 · 2027RTC 全箭' : '2027RTC 全箭 · 互動 3D 模型';
  if (av) { view && view.pause(); }
  else {
    const flow = location.hash === '#rocket-flow';
    if (view) { if (flow && view.mode() !== 'flow') view.setMode('flow'); startLoop(); } else if (flow) pendingMode = 'flow';
  }
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route);
route();
document.addEventListener('click', (e) => {
  const play = e.target.closest('[data-rk-play]'), focus = e.target.closest('[data-rk-focus]');
  if (!play && !focus) return;
  e.preventDefault(); if (!view) return;
  window.scrollTo({ top: 0, behavior: 'smooth' });
  if (play) view.playFromStart(); else view.focusGroup(focus.dataset.rkFocus);
});
boot();

async function boot() {
  const load = $('#rk-load');
  try {
    const buf = await fetchModel((got, total) => { load.textContent = `載入全箭模型… ${(got / 1e6).toFixed(1)} / ${(total / 1e6).toFixed(1)} MB`; });
    view = build(parseModel(buf));
    load.remove();
    try { view.shots(); } catch (err) { console.warn('縮圖失敗', err); }
    view.setMode(pendingMode, true); startLoop();
  } catch (err) { load.textContent = '模型載入失敗：' + err.message; console.error(err); }
}

/* ------------------------------------------------------------------ 場景 */
function build(nodes) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75));
  renderer.setClearColor(0x000000, 0);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, 1, 0.02, 400);
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enableDamping: true, dampingFactor: 0.08, screenSpacePanning: true, minDistance: 0.3, maxDistance: 80 });
  scene.add(new THREE.HemisphereLight(0xffffff, 0x9a9a94, 1.5));
  const sun = new THREE.DirectionalLight(0xffffff, 2.4); sun.position.set(4, 9, 6); scene.add(sun);
  const back2 = new THREE.DirectionalLight(0xffffff, 0.9); back2.position.set(-6, 3, -5); scene.add(back2);

  // 地面、刻度、空氣微粒（流程中用來看出移動）
  const world = new THREE.Group(); scene.add(world);
  const grid = new THREE.GridHelper(80, 80, 0x8c8c88, 0xc4c4bf); grid.material.transparent = true; grid.material.opacity = 0.55; world.add(grid);
  const flowOnly = new THREE.Group(); world.add(flowOnly);
  const rail = new THREE.Mesh(new THREE.BoxGeometry(0.02, 2.6, 0.02), new THREE.MeshStandardMaterial({ color: 0x222222 }));
  rail.position.set(0.09, 1.3, 0.09); flowOnly.add(rail);
  const pole = new THREE.Group(); flowOnly.add(pole);
  function label(text) {
    const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d');
    g.font = '600 30px "Helvetica Neue", Arial, sans-serif'; g.fillStyle = '#0b0b0b'; g.textBaseline = 'middle'; g.fillText(text, 6, 32);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), depthWrite: false })); s.scale.set(1.6, 0.4, 1); s.center.set(0, 0.5); return s;
  }
  {
    const px = -3.2, pz = -2.4, pts = [new THREE.Vector3(px, 0, pz), new THREE.Vector3(px, 36, pz)];
    for (let m = 0; m <= 3400; m += 500) { const y = m * K; pts.push(new THREE.Vector3(px, y, pz), new THREE.Vector3(px + 0.35, y, pz)); const l = label(m + ' m'); l.position.set(px + 0.45, y, pz); pole.add(l); }
    const ya = 3400 * K; pts.push(new THREE.Vector3(px, ya, pz), new THREE.Vector3(px + 0.6, ya, pz)); const la = label('頂點 3400 m'); la.position.set(px + 0.7, ya, pz); pole.add(la);
    pole.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0x0b0b0b })));
  }
  {
    const n = 900, arr = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { arr[i * 3] = -14 + Math.random() * 34; arr[i * 3 + 1] = 0.5 + Math.random() * 40; arr[i * 3 + 2] = -14 + Math.random() * 28; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(arr, 3));
    flowOnly.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0x6a6a66, size: 0.05, transparent: true, opacity: 0.55 })));
  }

  // 箭體分組：鼻錐段（鼻錐殼＋航電艙）、箭身段（上段、下段＋尾翼）；發動機由大會提供，不在模型中
  const noseG = new THREE.Group(), bodyG = new THREE.Group();
  const sub = { shell: new THREE.Group(), av: new THREE.Group(), upper: new THREE.Group(), lower: new THREE.Group() };
  noseG.add(sub.shell, sub.av); bodyG.add(sub.upper, sub.lower); scene.add(noseG, bodyG);
  const pickables = [], byKey = new Map();
  const reg = (key, m) => { if (!byKey.has(key)) byKey.set(key, []); byKey.get(key).push(m); pickables.push(m); };
  const pcbs = [];
  for (const { path, geo } of nodes) {
    const stem = stemOf(path), meta = PARTS[stem] || { n: stem, g: '其他', c: 0x999999, d: '' };
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: meta.c, metalness: meta.metal ? 0.65 : 0.08, roughness: meta.metal ? 0.32 : 0.62, side: THREE.DoubleSide }));
    m.userData = { key: path, stem, meta, shell: !!meta.shell };
    (stem.startsWith('NOSE_v2') ? sub.shell : stem.startsWith('avbay_') ? sub.av : stem.startsWith('上段箭身') ? sub.upper : sub.lower).add(m);
    reg(path, m);
    if (stem === 'avbay_v0_12_pcb_outline') { geo.computeBoundingBox(); pcbs.push(m); }
  }
  pcbs.sort((a, b) => a.geometry.boundingBox.min.y - b.geometry.boundingBox.min.y).forEach((m, i) => { m.userData.label = `電路板 第 ${i + 1} 片（由下往上）`; });

  // 示意零件（不在 CAD 中）
  const mat = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, side: THREE.DoubleSide });
  const schem = (stem, obj) => { obj.traverse((o) => { if (o.isMesh) { o.userData = { key: stem, stem, meta: PARTS[stem], sch: true }; reg(stem, o); } }); return obj; };
  const charges = new THREE.Group();
  for (const x of [-0.018, 0.018]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.012, 16), mat(PARTS.sch_charge.c)); c.position.set(x, 1.914, 0.025); charges.add(c); }
  noseG.add(schem('sch_charge', charges));
  const PACK = { drog: new THREE.Vector3(0, 1.855, 0), main: new THREE.Vector3(0, 1.6, 0), cord: new THREE.Vector3(0, 1.3, 0) };
  const drogPack = schem('sch_drogue', new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.1, 24), mat(PARTS.sch_drogue.c)));
  const cordPack = schem('sch_cord', new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.16, 20), mat(PARTS.sch_cord.c)));
  drogPack.position.copy(PACK.drog); cordPack.position.copy(PACK.cord); bodyG.add(drogPack, cordPack);
  const bundle = new THREE.Group();
  bundle.add(new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.34, 24), mat(PARTS.sch_main.c)));
  const band = new THREE.Mesh(new THREE.TorusGeometry(0.057, 0.004, 8, 32), mat(0x222222)); band.rotation.x = Math.PI / 2; bundle.add(band);
  for (const z of [-1, 1]) { const cut = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.045, 12), mat(0xc62828)); cut.position.set(0.062, 0, z * 0.02); bundle.add(cut); }
  scene.add(schem('sch_main', bundle));
  function canopy(R, L, color) { // 原點在傘繩匯集點，傘衣朝 +Y
    const g = new THREE.Group(), th = Math.PI / 2.2;
    const geo = new THREE.SphereGeometry(R, 32, 10, 0, Math.PI * 2, 0, th), pos = geo.attributes.position, cols = [];
    const c1 = new THREE.Color(color), c2 = new THREE.Color(0xf6f4ee);
    for (let i = 0; i < pos.count; i++) { const k = Math.floor(((Math.atan2(pos.getZ(i), pos.getX(i)) + Math.PI) / (Math.PI * 2)) * 12) % 2; const c = k ? c1 : c2; cols.push(c.r, c.g, c.b); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
    const dome = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide })); dome.position.y = L; g.add(dome);
    const rimR = Math.sin(th) * R, rimY = L + Math.cos(th) * R, l = [];
    for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2; l.push(0, 0, 0, Math.cos(a) * rimR, rimY, Math.sin(a) * rimR); }
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(l, 3));
    g.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: 0x6a6a66 }))); g.userData.dome = dome; return g;
  }
  const drogue = schem('sch_drogue', canopy(0.3, 0.75, 0xe2541e));
  const mainC = schem('sch_main', canopy(0.9, 1.6, 0xe2541e));
  scene.add(drogue, mainC);
  const tube = (c, r) => { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ color: c, roughness: 0.8 })); m.userData.r = r; m.visible = false; scene.add(m); return m; };
  const setTube = (m, curve) => { m.geometry.dispose(); m.geometry = new THREE.TubeGeometry(curve, 28, m.userData.r, 6, false); };
  const cordT = tube(0xcfc8b8, 0.008), drogT = tube(0xcfc8b8, 0.005), wireT = tube(0xc62828, 0.0045);
  const flash = new THREE.Mesh(new THREE.SphereGeometry(0.12, 24, 14), new THREE.MeshBasicMaterial({ color: 0xffb02e, transparent: true, opacity: 0, depthWrite: false })); scene.add(flash);
  const flame = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.7, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xff9a2e, transparent: true, opacity: 0.9 }));
  flame.rotation.x = Math.PI; flame.position.y = -0.35; bodyG.add(flame);
  // 軌跡線：整條淡色、已走過的部分加深
  const pathPts = []; for (let a = 2; a <= 34; a += 0.1) pathPts.push(refPoint(a));
  const pathAll = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pathPts), new THREE.LineDashedMaterial({ color: 0x8c8c88, dashSize: 0.25, gapSize: 0.18 }));
  pathAll.computeLineDistances(); flowOnly.add(pathAll);
  const pathDone = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pathPts), new THREE.LineBasicMaterial({ color: 0x0b0b0b })); flowOnly.add(pathDone);

  /* ---------------- 姿態 */
  const A_NOSE = new THREE.Vector3(0, 1.92, 0), A_BODY = new THREE.Vector3(0, 2.0, 0), UP = new THREE.Vector3(0, 1, 0);
  const Qz = (z) => new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), z);
  const Q_HANG_NOSE = Qz(Math.PI - 0.35), ID = new THREE.Quaternion();
  function refPoint(a) { // 箭尾（吊掛時亦為箭尾）位置
    const x = 5 * sstep(3, 10, a) + (a > 10 ? 2.2 * (a - 10) / 28 : 0);
    return new THREE.Vector3(x, altitude(a) * K, 0);
  }
  function pose(a) {
    const R = refPoint(a), pitch = THREE.MathUtils.degToRad(72) * sstep(3, 10.5, a), qf = Qz(-pitch);
    const sep = a >= 10.4 ? 0.95 * easeOut((a - 10.4) / 0.9) + 0.15 * sstep(11.3, 12.5, a) : 0;
    const h = sstep(12, 15.5, a), land = sstep(34, 36.5, a);
    const Bf = R.clone().add(A_BODY.clone().applyQuaternion(qf));
    const Jf = R.clone().add(new THREE.Vector3(0, sep, 0).add(A_NOSE).applyQuaternion(qf));
    const Bh = R.clone().add(A_BODY), Jh = Bh.clone().add(new THREE.Vector3(-0.45, 1.05, 0));
    const qb = qf.clone().slerp(ID, h), qn = qf.clone().slerp(Q_HANG_NOSE, h);
    const B = Bf.lerp(Bh, h);
    let J = Jf.lerp(Jh, h);
    let bodyQ = qb, bodyP = B.clone().sub(A_BODY.clone().applyQuaternion(qb)), noseQ = qn;
    if (land > 0) {
      bodyQ = Qz(-1.45 * land); bodyP = R.clone();
      J = J.clone().lerp(R.clone().add(new THREE.Vector3(-1.1, 0.075, 0.5)), land);
      noseQ = qn.clone().slerp(Qz(Math.PI / 2), land);
    }
    const noseP = J.clone().sub(A_NOSE.clone().applyQuaternion(noseQ));
    // 減速傘方向：飛行中拖在後方 → 吊掛時朝上 → 主傘張開後偏向一側 → 著地後倒下
    let dd = new THREE.Vector3(-0.65, 0.76, 0).lerp(UP, h);
    dd.lerp(new THREE.Vector3(-0.8, 0.6, 0), sstep(24, 25.6, a)).lerp(new THREE.Vector3(-1, 0.04, 0.2), land).normalize();
    const md = UP.clone().lerp(new THREE.Vector3(0.9, 0.05, -0.3), land).normalize();
    const sway = Math.sin(a * 1.3) * 0.04 * h * (1 - land);
    dd.x += sway; mainC.userData.dir = md;
    return {
      R, bodyP, bodyQ, noseP, noseQ, J, sep, h, land,
      drogueS: a < 10.65 ? 0 : 0.15 + 0.85 * back((a - 10.65) / 1.3), dd: dd.normalize(),
      mainS: a < 24.15 ? 0 : 0.08 + 0.92 * back((a - 24.2) / 1.5), md,
      flame: a >= 1.5 && a < 4.8 ? Math.min(1, (a - 1.5) / 0.2) * (1 - sstep(4.4, 4.8, a)) : 0,
      flashSep: a >= 10.4 && a < 11.1 ? (a - 10.4) / 0.7 : -1,
      flashCut: a >= 24 && a < 24.6 ? (a - 24) / 0.6 : -1,
      bundleOut: sstep(10.45, 11.2, a), packs: a < 10.45, cut: a >= 24.15,
    };
  }

  /* ---------------- 版面 */
  function resize() { const w = Math.max(1, stage.clientWidth), h = Math.max(1, stage.clientHeight); renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  new ResizeObserver(resize).observe(stage); resize();

  const HOME = { t: new THREE.Vector3(0, 1.2, 0), p: new THREE.Vector3(2.9, 1.9, 3.7) };
  const st = { mode: 'struct', a: 0, playing: false, speed: 1, sel: null, xray: false, explode: 0, follow: null, userZoom: false };
  let camTween = null;
  const flyTo = (t, p, ms = 900) => { camTween = { t0: performance.now(), ms, ft: controls.target.clone(), fp: camera.position.clone(), tt: t.clone(), tp: p.clone() }; };

  // 透視與爆炸
  function setXray(on) {
    st.xray = on; $('#rk-xray').classList.toggle('on', on); $('#rk-xray').setAttribute('aria-pressed', on);
    for (const m of pickables) if (m.userData.shell) { m.material.transparent = on; m.material.opacity = on ? 0.14 : 1; m.material.depthWrite = !on; m.material.needsUpdate = true; }
  }
  function setExplode(e) {
    st.explode = e; sub.shell.position.y = 0.9 * e; sub.av.position.y = 0.45 * e; charges.position.y = 0.45 * e;
    sub.lower.position.y = -0.35 * e;
    drogPack.position.y = PACK.drog.y + 0.2 * e; cordPack.position.y = PACK.cord.y - 0.1 * e;
    if (st.mode === 'struct') bundle.position.set(0, PACK.main.y + 0.05 * e, 0);
  }

  // 選取與說明
  const info = $('#rk-info');
  const introHTML = () => st.mode === 'flow'
    ? '<p class="rk-k">開傘流程</p><h2>從點火到著地</h2><p>按播放或拖曳下方時間軸。整段動畫連續播放，鏡頭跟著箭體移動；可以隨時旋轉、縮放或點選零件。</p>'
    : '<p class="rk-k">全箭結構</p><h2>點選任一零件</h2><p>拖曳旋轉、滾輪縮放、右鍵平移。標「示意」的傘、束帶、割繩器、火藥與吊繩不在 CAD 中，只表示位置與動作。</p><p>想看航電艙的 PCB 分層、天線與內部結構，切到上方的「航電艙」。</p>';
  function select(mesh, focus) {
    if (st.sel) for (const m of byKey.get(st.sel) || []) m.material.emissive && m.material.emissive.setHex(0x000000);
    st.sel = mesh ? mesh.userData.key : null;
    document.querySelectorAll('#rk-list button').forEach((b) => b.classList.toggle('on', b.dataset.key === st.sel));
    if (!mesh) { info.innerHTML = introHTML(); return; }
    const group = byKey.get(st.sel) || [mesh]; group.forEach((m) => m.material.emissive && m.material.emissive.setHex(0x2a3c55));
    const u = mesh.userData, same = pickables.filter((m) => m.userData.stem === u.stem && !u.sch).length;
    let size = '';
    if (!u.sch) { const b = new THREE.Box3(); group.forEach((m) => b.expandByObject(m)); const s = b.getSize(new THREE.Vector3()); size = `外框約 ${Math.round(s.x * 1000)} × ${Math.round(s.z * 1000)} × ${Math.round(s.y * 1000)} mm（沿箭軸最後一項）`; }
    info.innerHTML = `<p class="rk-k">${esc(u.meta.g)}${u.sch ? ' · 示意' : ''}${same > 1 ? ` · 同型 ${same} 件` : ''}</p><h2>${esc(u.label || u.meta.n)}</h2><p>${esc(u.meta.d || '')}</p>${u.sch ? '<p class="rk-m">示意模型，不是 CAD 零件。</p>' : `<p class="rk-m">${size}<br>檔案：${esc(u.stem)}</p>`}<div class="rk-acts">${u.meta.g === G.av ? '<a class="btn-black" href="#avbay">航電艙詳細檢視 →</a>' : ''}<button class="btn-line" id="rk-desel">清除選取</button></div>`;
    $('#rk-desel').addEventListener('click', () => select(null));
    if (focus) {
      scene.updateMatrixWorld(); const b = new THREE.Box3(); group.forEach((m) => b.expandByObject(m));
      const c = b.getCenter(new THREE.Vector3()), r = Math.max(0.15, b.getSize(new THREE.Vector3()).length());
      flyTo(c, c.clone().add(camera.position.clone().sub(controls.target).normalize().multiplyScalar(r * 2.3)));
    }
  }
  (function list() {
    const groups = new Map(), seen = new Set();
    for (const m of pickables) {
      const u = m.userData, key = u.sch ? u.stem : u.key; if (seen.has(key)) continue; seen.add(key);
      const many = !u.sch && pickables.filter((x) => x.userData.stem === u.stem).length > 1;
      if (!groups.has(u.meta.g)) groups.set(u.meta.g, []);
      groups.get(u.meta.g).push({ key, mesh: m, label: u.label || u.meta.n + (many && !u.label ? ' · ' + key.split('-').pop() : '') });
    }
    const el = $('#rk-list'); el.innerHTML = '<p class="rk-k">零件清單</p>';
    for (const g of [G.nose, G.av, G.rec, G.body]) {
      if (!groups.has(g)) continue;
      const d = document.createElement('details'); d.open = g === G.rec || g === G.nose;
      d.innerHTML = `<summary>${esc(g)}<span>${groups.get(g).length}</span></summary>`;
      for (const it of groups.get(g)) {
        const b = document.createElement('button'); b.type = 'button'; b.textContent = it.label; b.dataset.key = it.mesh.userData.key;
        b.addEventListener('click', () => { if (st.mode === 'flow') setMode('struct'); select(it.mesh, true); }); d.appendChild(b);
      }
      el.appendChild(d);
    }
  })();

  // 點選與滑過
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), tip = $('#rk-tip');
  const shown = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  function hit(e) {
    const r = canvas.getBoundingClientRect(); ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hits = ray.intersectObjects(pickables.filter(shown), false);
    return (hits.find((h) => !(st.xray && h.object.userData.shell)) || hits[0] || {}).object || null;
  }
  let down = null;
  canvas.addEventListener('pointerdown', (e) => { down = [e.clientX, e.clientY]; camTween = null; st.userZoom = st.userZoom || e.button === 1; });
  canvas.addEventListener('wheel', () => { st.userZoom = true; }, { passive: true });
  canvas.addEventListener('pointerup', (e) => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5) select(hit(e), false); down = null; });
  canvas.addEventListener('pointermove', (e) => {
    if (e.buttons) { tip.hidden = true; return; }
    const m = hit(e); canvas.classList.toggle('pick', !!m);
    if (!m) { tip.hidden = true; return; }
    const r = stage.getBoundingClientRect(); tip.hidden = false; tip.textContent = m.userData.label || m.userData.meta.n;
    tip.style.left = e.clientX - r.left + 'px'; tip.style.top = e.clientY - r.top + 'px';
  });
  canvas.addEventListener('pointerleave', () => { tip.hidden = true; });

  /* ---------------- 流程控制 */
  const scrub = $('#rk-scrub'), playBtn = $('#rk-play'), phasesEl = $('#rk-phases');
  scrub.max = T_END;
  $('#rk-marks').innerHTML = MARKS.map(([a, n]) => `<span style="left:${(a / T_END) * 100}%">${n}</span>`).join('');
  phasesEl.innerHTML = '<p class="rk-k">流程</p>' + PHASES.map((p, i) => `<button type="button" data-i="${i}"><b>${esc(p.n)}</b><span>${esc(p.d)}</span></button>`).join('');
  phasesEl.addEventListener('click', (e) => { const b = e.target.closest('button[data-i]'); if (b) { seek(PHASES[+b.dataset.i].a + 0.01); } });
  function setPlaying(on) {
    st.playing = on; playBtn.textContent = on ? '暫停' : st.a >= T_END ? '重播' : '播放'; playBtn.setAttribute('aria-pressed', on);
  }
  playBtn.addEventListener('click', () => { if (!st.playing && st.a >= T_END) seek(0); setPlaying(!st.playing); });
  $('#rk-speed').addEventListener('click', (e) => { st.speed = st.speed === 1 ? 2 : st.speed === 2 ? 0.5 : 1; e.currentTarget.textContent = st.speed + '×'; });
  scrub.addEventListener('input', () => { setPlaying(false); seek(+scrub.value, true); });
  function seek(a, fromScrub) { st.a = clamp(a, 0, T_END); if (!fromScrub) scrub.value = st.a; }
  window.addEventListener('keydown', (e) => {
    if (rocketView.hidden || st.mode !== 'flow' || e.target.matches('input:not([type=range]), textarea')) return;
    if (e.key === ' ') { e.preventDefault(); playBtn.click(); }
    else if (e.key === 'ArrowRight') seek(st.a + 1); else if (e.key === 'ArrowLeft') seek(st.a - 1);
  });

  function structPose() {
    noseG.position.set(0, 0, 0); noseG.quaternion.identity(); bodyG.position.set(0, 0, 0); bodyG.quaternion.identity();
    bundle.position.copy(PACK.main); bundle.quaternion.identity(); bundle.visible = drogPack.visible = cordPack.visible = true;
    drogue.visible = mainC.visible = flame.visible = cordT.visible = drogT.visible = wireT.visible = false; flash.material.opacity = 0;
  }
  function setMode(m, silent) {
    st.mode = m;
    document.querySelectorAll('[data-rk-mode]').forEach((b) => { b.classList.toggle('on', b.dataset.rkMode === m); b.setAttribute('aria-pressed', b.dataset.rkMode === m); });
    ov.classList.toggle('flow', m === 'flow');
    $('#rk-time').hidden = $('#rk-hud').hidden = phasesEl.hidden = m !== 'flow';
    $('#rk-list').hidden = m === 'flow'; $('#rk-exw').hidden = m === 'flow';
    flowOnly.visible = m === 'flow';
    $('#rk-ex').value = 0; setExplode(0); setXray(false); select(null);
    if (m === 'flow') {
      seek(0); setPlaying(false); st.follow = null; st.userZoom = false;
      applyFlow(0, true);
      const F = followPoint(0); flyTo(F, F.clone().add(new THREE.Vector3(0.55, 0.16, 1).normalize().multiplyScalar(dist(0))), 700);
      if (!silent) history.replaceState(null, '', '#rocket-flow');
    } else {
      setPlaying(false);
      structPose();
      flyTo(HOME.t, HOME.p, 800);
      if (!silent && location.hash) history.replaceState(null, '', '#rocket');
    }
  }
  document.querySelectorAll('[data-rk-mode]').forEach((b) => b.addEventListener('click', () => setMode(b.dataset.rkMode)));
  $('#rk-xray').addEventListener('click', () => setXray(!st.xray));
  $('#rk-ex').addEventListener('input', (e) => setExplode(+e.target.value));
  $('#rk-reset').addEventListener('click', () => { st.userZoom = false; if (st.mode === 'struct') flyTo(HOME.t, HOME.p); else { const F = followPoint(st.a); flyTo(F, F.clone().add(new THREE.Vector3(0.55, 0.16, 1).normalize().multiplyScalar(dist(st.a))), 700); } });

  const followPoint = (a) => {
    const P = pose(a), center = P.R.clone().add(new THREE.Vector3(0, 1.2, 0).applyQuaternion(P.bodyQ));
    const hang = P.R.clone().add(new THREE.Vector3(-0.2, 2.5, 0)), withMain = P.R.clone().add(new THREE.Vector3(-0.1, 3.4, 0));
    const land = P.R.clone().add(new THREE.Vector3(-0.3, 1.2, 0));
    return center.lerp(hang, sstep(10.6, 14, a)).lerp(withMain, sstep(24, 26, a)).lerp(land, sstep(33.5, 36.5, a));
  };
  const fitK = () => (camera.aspect < 1.1 ? Math.min(2.2, 1.1 / camera.aspect) : 1); // 直式畫面要退遠一點
  const dist = (a) => (6.5 + 1.5 * sstep(1.5, 6, a) + 1.5 * sstep(10.3, 13, a) + 3.5 * sstep(24, 26.5, a) - 3 * sstep(33.5, 37, a)) * fitK();

  const tmp = new THREE.Vector3();
  function applyFlow(a) {
    const P = pose(a);
    bodyG.position.copy(P.bodyP); bodyG.quaternion.copy(P.bodyQ);
    noseG.position.copy(P.noseP); noseG.quaternion.copy(P.noseQ);
    scene.updateMatrixWorld();
    const J = A_NOSE.clone().applyMatrix4(noseG.matrixWorld), B = A_BODY.clone().applyMatrix4(bodyG.matrixWorld);
    drogPack.visible = cordPack.visible = P.packs;
    const sepOn = a >= 10.4;
    cordT.visible = sepOn;
    let cordCurve = null;
    if (sepOn) {
      const L = J.distanceTo(B), mid = J.clone().lerp(B, 0.5).add(new THREE.Vector3(0, -0.12 * L * P.h, 0));
      cordCurve = new THREE.QuadraticBezierCurve3(J, mid, B); setTube(cordT, cordCurve);
    }
    // 主傘束：在艙內 → 拉出到吊繩上靠近鼻錐處 → 割繩後消失
    const packed = PACK.main.clone().applyMatrix4(bodyG.matrixWorld);
    const M = cordCurve ? cordCurve.getPoint(0.28) : packed;
    bundle.visible = !P.cut;
    bundle.position.copy(packed.lerp(M, P.bundleOut));
    if (cordCurve) bundle.quaternion.setFromUnitVectors(UP, cordCurve.getTangent(0.28).negate()).slerp(bodyG.quaternion, 1 - P.bundleOut);
    else bundle.quaternion.copy(bodyG.quaternion);
    wireT.visible = sepOn && !P.cut && P.bundleOut > 0.05;
    if (wireT.visible) setTube(wireT, new THREE.LineCurve3(J.clone().add(new THREE.Vector3(0.03, 0, 0)), bundle.position.clone().add(new THREE.Vector3(0.06, 0, 0).applyQuaternion(bundle.quaternion))));
    drogue.visible = P.drogueS > 0.01; drogT.visible = drogue.visible;
    if (drogue.visible) {
      const apex = J.clone().add(P.dd.clone().multiplyScalar(0.05));
      drogue.position.copy(apex); drogue.quaternion.setFromUnitVectors(UP, P.dd); drogue.scale.set(P.drogueS, P.drogueS * (1 + 0.6 * (1 - P.drogueS)), P.drogueS);
      setTube(drogT, new THREE.LineCurve3(J.clone(), apex.clone()));
    }
    mainC.visible = P.mainS > 0.01;
    if (mainC.visible) {
      mainC.position.copy(M); mainC.quaternion.setFromUnitVectors(UP, P.md);
      const s = P.mainS * (1 - 0.4 * P.land); mainC.scale.set(s, s * (1 + 0.8 * (1 - Math.min(1, P.mainS))) * (1 - 0.7 * P.land), s);
    }
    flame.visible = P.flame > 0.02; flame.scale.set(1, P.flame * (0.85 + 0.15 * Math.sin(performance.now() / 35)), 1);
    const fl = P.flashSep >= 0 ? [P.flashSep, J.clone().lerp(B, 0.5)] : P.flashCut >= 0 ? [P.flashCut, M] : null;
    if (fl) { flash.position.copy(fl[1]); flash.scale.setScalar(0.4 + 2.6 * fl[0]); flash.material.opacity = 0.95 * (1 - fl[0]); } else flash.material.opacity = 0;
    // 已走過的軌跡
    const n = clamp(Math.floor((a - 2) / 0.1) + 1, 0, pathPts.length); pathDone.geometry.setDrawRange(0, n);
    // 讀數
    const T = lerpTable(MISSION_T, a), alt = altitude(a);
    $('#rk-t').textContent = (T < 0 ? '−' : '') + Math.abs(T).toFixed(1);
    $('#rk-alt').textContent = Math.round(alt).toLocaleString('zh-TW');
    let ph = 0; PHASES.forEach((p, i) => { if (a >= p.a) ph = i; });
    $('#rk-phase').textContent = PHASES[ph].n;
    if (st.phase !== ph) { st.phase = ph; phasesEl.querySelectorAll('button').forEach((b, i) => b.classList.toggle('on', i === ph)); }
    return P;
  }

  /* ---------------- 主迴圈 */
  camera.position.copy(HOME.p); controls.target.copy(HOME.t);
  const clock = new THREE.Clock();
  function frame() {
    if (rocketView.hidden) { rafOn = false; return; }
    requestAnimationFrame(frame);
    const dt = Math.min(clock.getDelta(), 0.05);
    if (camTween) {
      const k = clamp((performance.now() - camTween.t0) / camTween.ms, 0, 1), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      controls.target.lerpVectors(camTween.ft, camTween.tt, e); camera.position.lerpVectors(camTween.fp, camTween.tp, e);
      if (k >= 1) camTween = null;
    }
    if (st.mode === 'flow') {
      if (st.playing) { seek(st.a + dt * st.speed); if (st.a >= T_END) setPlaying(false); }
      applyFlow(st.a);
      // 鏡頭跟隨：平移相機與目標，保留使用者轉的角度；沒手動縮放時自動調整距離
      const F = followPoint(st.a);
      if (st.follow && !camTween) {
        tmp.copy(F).sub(st.follow); camera.position.add(tmp); controls.target.add(tmp);
        if (!st.userZoom && !down) {
          const dir = camera.position.clone().sub(controls.target), d = dir.length(), want = dist(st.a);
          camera.position.copy(controls.target).add(dir.multiplyScalar((d + (want - d) * Math.min(1, dt * 2.5)) / d));
        }
      }
      st.follow = F.clone();
    }
    controls.update();
    renderer.render(scene, camera);
  }
  /* ---------------- 首頁區塊用的縮圖與按鈕 */
  const GROUP = {
    nose: (m) => m.userData.stem.startsWith('NOSE_v2'), av: (m) => m.userData.meta.g === G.av,
    body: (m) => m.userData.meta.g === G.body,
  };
  function focusGroup(k) {
    if (st.mode !== 'struct') setMode('struct');
    const ms = pickables.filter((m) => !m.userData.sch && GROUP[k] && GROUP[k](m)); if (!ms.length) return;
    select(ms.find((m) => !m.userData.shell) || ms[0], false);
    if (k !== 'nose' && k !== 'av') setXray(true);
    scene.updateMatrixWorld(); const b = new THREE.Box3(); ms.forEach((m) => b.expandByObject(m));
    const c = b.getCenter(new THREE.Vector3()), r = Math.max(0.3, b.getSize(new THREE.Vector3()).length());
    flyTo(c, c.clone().add(new THREE.Vector3(0.62, 0.3, 0.75).normalize().multiplyScalar(r * 1.6)));
  }
  function shots() {
    const imgs = document.querySelectorAll('img[data-rkshot]'); if (!imgs.length) return;
    const vis = new Map(); scene.traverse((o) => vis.set(o, o.visible));
    const pr = renderer.getPixelRatio(), cam = new THREE.PerspectiveCamera(26, 1, 0.02, 400);
    for (const img of imgs) {
      const k = img.dataset.rkshot, w = +img.getAttribute('width') || 480, h = +img.getAttribute('height') || 360;
      scene.traverse((o) => { o.visible = vis.get(o); });
      grid.visible = false; flowOnly.visible = false;
      const box = new THREE.Box3(); let az = 34, el = 16;
      if (k === 'rec' || k === 'hang') {
        applyFlow(k === 'rec' ? 26.8 : 11.7); scene.updateMatrixWorld();
        for (const o of [noseG, bodyG, bundle, drogue, mainC]) if (o.visible) box.expandByObject(o);
        az = k === 'rec' ? 20 : 12; el = k === 'rec' ? 6 : 10;
      } else {
        structPose(); scene.updateMatrixWorld();
        for (const m of pickables) { m.visible = !m.userData.sch && GROUP[k](m); if (m.visible) box.expandByObject(m); }
      }
      const c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3());
      const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(el), t = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2));
      const need = Math.max(s.y, Math.hypot(s.x, s.z) / (w / h)) / 2 / t * 1.18 + Math.max(s.x, s.z) / 2;
      cam.aspect = w / h; cam.updateProjectionMatrix();
      cam.position.copy(c).add(new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(need)); cam.lookAt(c);
      renderer.setPixelRatio(1); renderer.setSize(w, h, false); renderer.render(scene, cam);
      try { img.src = canvas.toDataURL('image/png'); } catch (err) { img.hidden = true; }
    }
    scene.traverse((o) => { o.visible = vis.get(o); });
    renderer.setPixelRatio(pr); resize(); structPose();
  }
  function playFromStart() { setMode('flow'); seek(0); setPlaying(true); }
  info.innerHTML = introHTML();
  return { setMode, frame, shots, focusGroup, playFromStart, mode: () => st.mode, pause() { setPlaying(false); } };
}
