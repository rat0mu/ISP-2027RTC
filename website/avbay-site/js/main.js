import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { buildAvbay, timeUniform } from './model.js';
import { createFX } from './fx.js';
import { PRESETS, INNER_PRESET, PINS, STACK, LAYERS } from './data.js';
import * as UI from './ui.js';

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const app = $('#app'), stageEl = $('#stage'), canvas = $('#gl');
const SC = 0.1; // 1 世界單位 = 1 cm = 10 CAD mm
const cad = (a) => new THREE.Vector3(a[0] * SC, a[2] * SC, -a[1] * SC);
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

/* ------------------------------------------------------------------ 渲染器與場景 */
const useFX = new URLSearchParams(location.search).get('bloom') === '1'; // 泛光後處理預設關閉（部分顯示卡會黑屏），?bloom=1 開啟
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: !useFX, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.setClearColor(0x000000, 0); // 背景透明：淺灰底與大標題由頁面 CSS 提供

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, 1, 0.05, 2000);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.85;

const key = new THREE.DirectionalLight(0xffffff, 3.2);
key.position.set(42, 75, 52); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03;
Object.assign(key.shadow.camera, { left: -60, right: 60, top: 80, bottom: -40, near: 10, far: 240 });
scene.add(key);
const rimC = new THREE.DirectionalLight(0xffffff, 1.6); rimC.position.set(-60, 30, -45); scene.add(rimC);
const rimP = new THREE.DirectionalLight(0xf2f2f2, 1.2); rimP.position.set(55, 12, -70); scene.add(rimP);
scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8a86, 0.9));
const glow = new THREE.PointLight(0xffffff, 0, 36, 2); glow.position.set(0, 4, 0); scene.add(glow);

const fx = createFX(scene, renderer);
const { root, parts } = buildAvbay();
scene.add(root);
UI.setNames(parts);
// 鼻錐殼不參與點選與陰影
parts.nose.group.traverse((o) => { if (o.name === 'nose-shell') { o.raycast = () => {}; o.castShadow = false; o.receiveShadow = false; } });

// 軸線（展開時顯示）
const axisLine = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, -6, 0), new THREE.Vector3(0, 66, 0)]), new THREE.LineDashedMaterial({ color: 0x111111, dashSize: 0.8, gapSize: 0.6, transparent: true, opacity: 0 }));
axisLine.computeLineDistances(); scene.add(axisLine);

// 後處理緩衝區：與渲染器同一像素比；MSAA 只在 GPU 支援時開，避免部分顯示卡把緩衝區畫成黑塊
const msaa = Math.min(4, renderer.capabilities.maxSamples || 0);
const composer = !useFX ? null : new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: msaa }));
if (composer) {
  composer.setPixelRatio(renderer.getPixelRatio());
  composer.addPass(new RenderPass(scene, camera));
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(4, 4), 0.5, 0.55, 0.92));
  composer.addPass(new OutputPass());
}

/* ------------------------------------------------------------------ 控制 */
const controls = new OrbitControls(camera, canvas);
Object.assign(controls, { enableDamping: true, dampingFactor: 0.07, rotateSpeed: 0.7, zoomSpeed: 0.95, screenSpacePanning: true, minDistance: 2.2, maxDistance: 260, autoRotateSpeed: 1.1 });
controls.mouseButtons = { LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN };

const state = { selected: null, hover: null, inner: false, explode: 0, explodeT: 0, nose: false, noseBeforeInner: false, labels: true, tab: 'overview', capture: false };

function placeCamera(target, az, el, dist) {
  const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180;
  return { target: target.clone(), pos: target.clone().add(new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(dist)) };
}
function currentSpherical() {
  const d = camera.position.clone().sub(controls.target), dist = d.length();
  return { dist, az: (Math.atan2(d.x, d.z) * 180) / Math.PI, el: (Math.asin(d.y / dist) * 180) / Math.PI };
}
let tween = null;
function flyTo(target, pos, dur = 1.3) {
  tween = { t0: performance.now(), dur: dur * 1000, p0: camera.position.clone(), p1: pos.clone(), t0v: controls.target.clone(), t1v: target.clone() };
}
function flySph(targetCad, az, el, dist, dur) {
  const c = placeCamera(cad(targetCad), az ?? currentSpherical().az, el ?? currentSpherical().el, dist);
  flyTo(c.target, c.pos, dur);
}
function zoomBy(f) {
  const s = currentSpherical(), d = clamp(s.dist * f, controls.minDistance, controls.maxDistance);
  const dir = camera.position.clone().sub(controls.target).normalize();
  flyTo(controls.target, controls.target.clone().add(dir.multiplyScalar(d)), 0.35);
}
function fitDist(base) { // 窄舞台時退後，讓模型約佔 80% 高度且不被左右裁切
  const asp = stageEl.clientWidth / stageEl.clientHeight;
  return asp < 0.75 ? base * (0.75 / asp) * 0.85 : base;
}
function goOverview(dur) { const p = PRESETS[0]; flySph(p.target, p.az, p.el, fitDist(p.dist), dur); }
function focusPart(id, dur = 1.1) {
  const p = parts[id]; if (!p) return;
  root.updateMatrixWorld(true);
  // focus 為零件本地 CAD 座標；group 的世界矩陣已含展開位移
  const world = p.group.localToWorld(new THREE.Vector3(...p.focus));
  const s = currentSpherical();
  const dist = clamp(p.radius * SC * (LAYERS[id] ? 4.2 : 2.7), 6, 90);
  const c = placeCamera(world, s.az, clamp(s.el, 6, 40), dist);
  flyTo(c.target, c.pos, dur);
}

/* ------------------------------------------------------------------ 尺寸 */
function resize() {
  const w = Math.max(1, stageEl.clientWidth), h = Math.max(1, stageEl.clientHeight);
  renderer.setSize(w, h, false); if (composer) { composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(w, h); }
  camera.aspect = w / h; camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(stageEl);
// 頁面可往下捲：一般滾輪交給頁面，Ctrl／⌘＋滾輪（或觸控板雙指縮放）才縮放模型
let wheelHintT = 0;
stageEl.addEventListener('wheel', (e) => {
  if (e.ctrlKey || e.metaKey) return;
  e.stopPropagation();
  const h = $('#wheel-hint'); if (h) { h.classList.add('show'); clearTimeout(wheelHintT); wheelHintT = setTimeout(() => h.classList.remove('show'), 1400); }
}, { capture: true, passive: true });
canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); setTimeout(() => location.reload(), 300); });
resize();

/* ------------------------------------------------------------------ 零件狀態（淡化 / 高亮） */
const partList = Object.values(parts);
for (const p of partList) {
  p.op = 1; p.opT = 1; p.hl = 0; p.hlT = 0;
  p.mats = [...new Set(p.meshes.map((m) => m.material))];
  for (const m of p.mats) m.userData.base = { op: m.opacity, tr: m.transparent, dw: m.depthWrite, e: m.emissive ? m.emissive.clone() : null, ei: m.emissiveIntensity ?? 0, hasMap: !!m.emissiveMap };
}
const accentCache = {}; const accentOf = (p) => (accentCache[p.id] ||= new THREE.Color(p.accent));

function applyPartVisuals(p, t, k) {
  p.op += (p.opT - p.op) * k; p.hl += (p.hlT - p.hl) * Math.min(1, k * 1.5);
  if (Math.abs(p.opT - p.op) < 0.002) p.op = p.opT;
  const pulse = 0.5 + 0.5 * Math.sin(t * 4);
  for (const m of p.mats) {
    const b = m.userData.base;
    m.opacity = b.op * p.op;
    const tr = b.tr || p.op < 0.995;
    if (m.transparent !== tr) { m.transparent = tr; m.needsUpdate = true; } // 切換 transparent 會改變著色器的 OPAQUE 定義，必須重編譯
    m.depthWrite = b.dw && p.op > 0.6;
    if (m.emissive) {
      if (b.hasMap) { m.emissiveIntensity = b.ei + p.hl * (1.1 + pulse * 0.9); }
      else if (b.e) { m.emissive.copy(b.e).lerp(accentOf(p), p.hl * 0.3); m.emissiveIntensity = b.ei + p.hl * pulse * 0.25; }
    }
  }
  p.group.visible = p.visible !== false && p.op > 0.02;
}

function refreshTargets() {
  for (const p of partList) {
    p.hlT = p.id === state.selected ? 1 : p.id === state.hover ? 0.45 : 0;
    p.opT = 1;
    if (state.inner) {
      if (p.id === 'hardware') p.opT = 0.35;
      if (p.id === 'bay') p.opT = 0.4;
      if (p.id === 'nose') p.opT = state.nose ? 0.5 : 0;
      if (state.selected && p.id !== state.selected) p.opT = Math.min(p.opT || 0, 0.28);
      if (state.selected && p.id === 'nose' && !state.nose) p.opT = 0;
    } else if (p.id === 'nose') p.opT = state.nose ? 1 : 0;
  }
  // 選到子零件時，其所屬容器（設備艙）保持半透明，避免擋住
  if (state.selected && ['tracker', 'gps', 'cap', 'ant433', 'antTrk', 'gnss', 'ant923', 'antRec'].includes(state.selected)) parts.bay.opT = Math.min(parts.bay.opT, state.inner ? 0.3 : 1);
}

/* ------------------------------------------------------------------ 選取 */
function select(id, { focus = false } = {}) {
  state.selected = id && parts[id] ? id : null;
  refreshTargets();
  renderSelected();
  $$('[data-part]').forEach((el) => el.classList.toggle('on', el.dataset.part === state.selected));
  $$('.pin').forEach((el) => el.classList.toggle('on', el.dataset.part === state.selected));
  if (state.inner) { const cap = $('#caption'); if (cap && id) cap.innerHTML = UI.captionFor(id); }
  if (focus && state.selected) focusPart(state.selected);
}
function renderSelected() {
  const box = $('#selected');
  app.classList.toggle('has-sel', !!state.selected);
  const mobile = matchMedia('(max-width: 900px)').matches;
  if (mobile && state.selected && !state.inner) app.classList.add('panel-open');
  const ic = $('#inner-card'); if (ic) ic.innerHTML = state.inner && mobile ? (state.selected ? UI.cardHTML(state.selected) : '') : '';
  if (state.selected) { box.innerHTML = UI.cardHTML(state.selected); box.hidden = false; box.scrollTop = 0; }
  else if (state.inner) { box.innerHTML = UI.innerIntroHTML(); box.hidden = false; }
  else { box.hidden = true; box.innerHTML = ''; }
}

/* ------------------------------------------------------------------ 標註點 */
const pinsEl = $('#pins');
let pinDefs = [];
function buildPins() {
  pinsEl.innerHTML = '';
  const defs = state.inner
    ? [...['l4', 'l3', 'l2', 'l1'].map((id) => ({ part: id, local: [58, 0, 0.8 + 0], label: parts[id].name, color: LAYERS[id].color })),
      { part: 'tracker', local: [18, 0, 215], label: '公版追蹤器', color: '#6dff9a' }, { part: 'cover', local: [26, 0, 150], label: '側蓋（已抽出）', color: '#ff9d4d' }]
    : PINS;
  pinDefs = defs.map((d) => {
    const b = document.createElement('button');
    b.className = 'pin'; b.dataset.part = d.part; b.style.setProperty('--c', d.color);
    b.innerHTML = `<span class="dot"></span><span class="lab">${d.label}</span>`;
    b.addEventListener('click', (e) => { e.stopPropagation(); select(state.selected === d.part ? null : d.part, { focus: state.selected !== d.part }); });
    pinsEl.appendChild(b);
    return { ...d, el: b, v: new THREE.Vector3() };
  });
}
const tmpV = new THREE.Vector3();
function updatePins() {
  const w = stageEl.clientWidth, h = stageEl.clientHeight;
  for (const d of pinDefs) {
    const p = parts[d.part];
    let local = d.local;
    if (state.inner && LAYERS[d.part]) local = [58, 0, 0.8 + 0]; // 板邊
    if (LAYERS[d.part]) local = [58, 0, P_Z[d.part] + 0.8];
    d.v.set(local[0], local[1], local[2]);
    p.group.localToWorld(d.v);
    tmpV.copy(d.v).project(camera);
    const vis = tmpV.z < 1 && Math.abs(tmpV.x) < 1.1 && Math.abs(tmpV.y) < 1.1;
    d.el.style.transform = `translate(${((tmpV.x * 0.5 + 0.5) * w).toFixed(1)}px, ${((-tmpV.y * 0.5 + 0.5) * h).toFixed(1)}px) translate(-7px,-7px)`;
    d.el.classList.toggle('hidden', !vis || (p.op < 0.3 && state.selected !== d.part));
  }
}
const P_Z = { l1: 16, l2: 29.41, l3: 42.82, l4: 56.23 };

/* ------------------------------------------------------------------ 點選與懸停 */
const ray = new THREE.Raycaster(); const ndc = new THREE.Vector2();
function pick(ev) {
  const r = canvas.getBoundingClientRect();
  ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const objs = [];
  for (const p of partList) if (p.group.visible && p.op > 0.3) objs.push(...p.meshes);
  const hits = ray.intersectObjects(objs, false);
  for (const h of hits) { let o = h.object; while (o && !o.userData.partId) o = o.parent; if (o) return o.userData.partId; }
  return null;
}
let down = null;
canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; canvas.classList.add('grab'); tween = null; });
window.addEventListener('pointerup', (e) => { canvas.classList.remove('grab'); });
canvas.addEventListener('pointerup', (e) => {
  if (!down) return;
  const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y), dt = performance.now() - down.t; down = null;
  if (moved < 5 && dt < 600) { const id = pick(e); select(id === state.selected && !state.inner ? null : id); }
});
canvas.addEventListener('dblclick', (e) => { const id = pick(e); if (id) select(id, { focus: true }); });
let hoverRaf = 0;
canvas.addEventListener('pointermove', (e) => {
  if (down || hoverRaf) return;
  hoverRaf = requestAnimationFrame(() => {
    hoverRaf = 0;
    const id = pick(e);
    if (id !== state.hover) { state.hover = id; refreshTargets(); }
    canvas.classList.toggle('pick', !!id);
    const tip = $('#tip');
    if (id) { tip.hidden = false; tip.textContent = parts[id].name; const r = stageEl.getBoundingClientRect(); tip.style.left = e.clientX - r.left + 'px'; tip.style.top = e.clientY - r.top + 'px'; } else tip.hidden = true;
  });
});
canvas.addEventListener('pointerleave', () => { state.hover = null; $('#tip').hidden = true; refreshTargets(); });

/* ------------------------------------------------------------------ 介面事件 */
function setTab(name) {
  state.tab = name; UI.renderTab(name);
  $$('#tabs button').forEach((b) => b.classList.toggle('on', b.dataset.tab === name));
  $$('[data-part]', $('#panel-body')).forEach((el) => el.classList.toggle('on', el.dataset.part === state.selected));
}
function toggleBtn(act, on) { const b = $(`[data-act="${act}"]`); if (b) b.classList.toggle('on', on); }

function setNose(on) { state.nose = on; toggleBtn('nose', on); refreshTargets(); }

function openInner() {
  if (state.inner) return;
  state.inner = true; state.noseBeforeInner = state.nose; state.nose = false; toggleBtn('nose', false);
  app.classList.add('inner-open', 'panel-open');
  $('#inner').hidden = false; $('#inner').innerHTML = UI.innerLeftHTML();
  state.explodeT = 1; toggleBtn('inner', true);
  buildPins(); select(null);
  const p = INNER_PRESET; flySph(p.target, p.az, p.el, fitDist(p.dist), 1.8);
  document.title = '航電艙內部結構 · 2027RTC 全箭';
}
function closeInner() {
  if (!state.inner) return;
  state.inner = false; state.explodeT = 0; app.classList.remove('inner-open'); $('#inner').hidden = true; toggleBtn('inner', false);
  setNose(state.noseBeforeInner); buildPins(); select(null); goOverview(1.6);
  document.title = '航電艙 · 2027RTC 全箭';
}

function openDetailMenu() {
  const m = $('#detail-menu');
  if (!m.hidden) { m.hidden = true; return; }
  m.innerHTML = `<h5>靠近觀察表面細節</h5>${state.selected ? `<button class="chip" data-focus="${state.selected}" style="border-color:var(--cy);color:var(--cy-2)">⌖ 聚焦：${parts[state.selected].name}</button>` : ''}${PRESETS.slice(1).map((p) => `<button class="chip" data-preset="${p.id}">${p.name}</button>`).join('')}`;
  m.hidden = false;
}

document.addEventListener('click', (e) => {
  const t = e.target.closest('button, .ant, .seg, .lab, .node, .layer-row'); if (!t) { if (!e.target.closest('#detail-menu')) $('#detail-menu').hidden = true; return; }
  const d = t.dataset;
  if (d.act) {
    switch (d.act) {
      case 'zoom-in': zoomBy(0.62); break;
      case 'zoom-out': zoomBy(1.6); break;
      case 'detail': openDetailMenu(); return;
      case 'reset': select(null); goOverview(1.3); break;
      case 'rotate': controls.autoRotate = !controls.autoRotate; toggleBtn('rotate', controls.autoRotate); break;
      case 'rf': state.rf = !state.rf; fx.setRF(state.rf); toggleBtn('rf', state.rf); break;
      case 'scan': state.scan = !state.scan; fx.setScan(state.scan); toggleBtn('scan', state.scan); break;
      case 'nose': setNose(!state.nose); break;
      case 'inner': state.inner ? closeInner() : openInner(); break;
    }
  } else if (d.action === 'inner') openInner();
  else if (d.action === 'close-inner') closeInner();
  else if (d.action === 'clear') select(null);
  else if (d.tab) { if (state.selected && !state.inner) select(null); setTab(d.tab); app.classList.add('panel-open'); }
  else if (d.itab) { $$('.seg-tabs button').forEach((b) => b.classList.toggle('on', b === t)); UI.setDiagram(d.itab); $$('#diagram-wrap [data-part]').forEach((el) => el.classList.toggle('on', el.dataset.part === state.selected)); }
  else if (d.preset) {
    const p = PRESETS.find((x) => x.id === d.preset);
    if (state.inner) closeInner();
    if (p.nose) setNose(true);
    if (p.part) select(p.part); else select(null);
    flySph(p.target, p.az, p.el, fitDist(p.dist), 1.5); $('#detail-menu').hidden = true;
  } else if (d.focus) { select(d.focus, { focus: true }); $('#detail-menu').hidden = true; }
  else if (d.part) { const off = state.selected === d.part && !state.inner; select(off ? null : d.part, { focus: !off }); }
  if (d.act !== 'detail' && !e.target.closest('#detail-menu')) $('#detail-menu').hidden = true;
});
// 滑過示意圖標籤 → 預覽簡短說明
document.addEventListener('pointerover', (e) => {
  if (!state.inner) return;
  const el = e.target.closest('#diagram-wrap [data-part], #inner-list [data-part]');
  const cap = $('#caption'); if (!cap) return;
  const id = el ? el.dataset.part : state.selected;
  cap.innerHTML = id ? UI.captionFor(id) : '<b>點選示意圖或 3D 模型中的任一層</b><span>滑過標籤可預覽該層的簡短說明；點選後右側顯示完整資料，3D 視圖會高亮該層。</span>';
  if (el) { state.hover = el.dataset.part; refreshTargets(); }
});
document.addEventListener('pointerout', (e) => { if (state.inner && e.target.closest('#diagram-wrap [data-part], #inner-list [data-part]')) { state.hover = null; refreshTargets(); } });

$('#panel-toggle').addEventListener('click', () => app.classList.toggle('panel-open'));
window.addEventListener('keydown', (e) => {
  if (e.target.matches('input, textarea') || !document.body.classList.contains('view-avbay')) return;
  if (e.key === '+' || e.key === '=') zoomBy(0.62);
  else if (e.key === '-' || e.key === '_') zoomBy(1.6);
  else if (e.key === 'r' || e.key === 'R') { select(null); goOverview(1.2); }
  else if (e.key === 'i' || e.key === 'I') state.inner ? closeInner() : openInner();
  else if (e.key === 'Escape') { if (!$('#detail-menu').hidden) $('#detail-menu').hidden = true; else if (state.selected) select(null); else if (state.inner) closeInner(); }
});

/* ------------------------------------------------------------------ RF 來源 */
for (const [id, local, color] of [['ant433', [0, 0, 436 - 286], '#ffa94d'], ['ant923', [-2, -45, 152], '#4da3ff'], ['antTrk', [14, 14, 366 - 286], '#6dff9a'], ['antRec', [-2, 66, 125], '#ff5c7a']]) {
  const abs = id === 'ant433' || id === 'antTrk' ? [local[0], local[1], local[2] + 286] : local; // 頂面天線：local 為相對 SMA 頂端
  fx.addRFSource((v) => { v.set(...abs); parts[id].group.localToWorld(v); }, color);
}

/* ------------------------------------------------------------------ 下方區塊的縮圖 */
// 用同一個渲染器把指定零件單獨畫成透明背景 PNG，給下方區塊當產品照；失敗時區塊只顯示文字。
function snapshot(ids, view, w, h) {
  const vis = partList.map((p) => p.group.visible);
  partList.forEach((p) => { p.group.visible = ids.includes(p.id); });
  fx.group.visible = false; axisLine.visible = false;
  const cam = new THREE.PerspectiveCamera(view.fov || 28, w / h, 0.05, 2000);
  const c = placeCamera(cad(view.target), view.az, view.el, view.dist);
  cam.position.copy(c.pos); cam.lookAt(c.target);
  const pr = renderer.getPixelRatio();
  let url = '';
  try {
    renderer.setPixelRatio(1); renderer.setSize(w, h, false);
    renderer.render(scene, cam); url = canvas.toDataURL('image/png');
  } catch (err) { console.warn('snapshot failed', err); }
  renderer.setPixelRatio(pr); resize();
  partList.forEach((p, i) => { p.group.visible = vis[i]; });
  fx.group.visible = true; axisLine.visible = true;
  return url;
}
const SHOTS = {
  l1: [['l1'], { target: [0, 0, 16], az: 25, el: 38, dist: 24 }],
  l2: [['l2'], { target: [0, 0, 29], az: 25, el: 38, dist: 24 }],
  l3: [['l3'], { target: [0, 0, 43], az: 25, el: 38, dist: 24 }],
  l4: [['l4'], { target: [0, 0, 56], az: 25, el: 38, dist: 24 }],
  top: [['bay', 'tracker', 'gps', 'cap', 'ant433', 'antTrk', 'gnss', 'ant923', 'antRec'], { target: [0, 0, 270], az: 35, el: 14, dist: 78 }],
  stack: [partList.map((p) => p.id).filter((id) => id !== 'nose'), { target: [0, 0, 70], az: 32, el: 16, dist: 46 }],
};
function fillSections() {
  for (const img of $$('img[data-shot]')) {
    const [ids, view] = SHOTS[img.dataset.shot];
    const w = +img.getAttribute('width') || 480, h = +img.getAttribute('height') || 360;
    const url = snapshot(ids, view, w, h);
    if (url) img.src = url; else img.hidden = true;
  }
}
$$('[data-goto]').forEach((el) => el.addEventListener('click', (e) => {
  e.preventDefault();
  const id = el.dataset.goto;
  window.scrollTo({ top: 0, behavior: 'smooth' });
  if (state.inner && !['l1', 'l2', 'l3', 'l4'].includes(id)) closeInner();
  app.classList.add('panel-open');
  setTimeout(() => select(id, { focus: true }), 250);
}));

/* ------------------------------------------------------------------ 主迴圈 */
const clock = new THREE.Clock();
const readout = { az: $('#r-az'), el: $('#r-el'), d: $('#r-d') };
let frame = 0;
function loop() {
  if (!document.body.classList.contains('view-avbay')) { clock.getDelta(); requestAnimationFrame(loop); return; } // 不在航電艙檢視時暫停渲染
  const raw = clock.getDelta(), dt = Math.min(raw, 0.05), t = clock.elapsedTime; clock.rawDt = Math.min(raw, 0.5);
  timeUniform.value = t;
  // 鏡頭補間
  if (tween) {
    const k = clamp((performance.now() - tween.t0) / tween.dur, 0, 1), e = ease(k);
    camera.position.lerpVectors(tween.p0, tween.p1, e); controls.target.lerpVectors(tween.t0v, tween.t1v, e);
    if (k >= 1) tween = null;
  }
  controls.update();
  // 展開動畫
  state.explode += (state.explodeT - state.explode) * Math.min(1, dt * 3.2);
  if (Math.abs(state.explodeT - state.explode) < 0.0005) state.explode = state.explodeT;
  const ex = ease(clamp(state.explode, 0, 1));
  for (const p of partList) { p.group.position.copy(p.explode).multiplyScalar(ex); applyPartVisuals(p, t, 1 - Math.exp(-clock.rawDt * 7)); }
  axisLine.material.opacity = ex * 0.55;
  fx.update(t);
  if (composer) composer.render(); else renderer.render(scene, camera);
  updatePins();
  if ((frame++ & 3) === 0) {
    const s = currentSpherical();
    readout.az.textContent = String(Math.round(((s.az % 360) + 360) % 360)).padStart(3, '0'); readout.el.textContent = String(Math.round(s.el)).padStart(2, '0'); readout.d.textContent = s.dist.toFixed(1);
  }
  requestAnimationFrame(loop);
}

/* ------------------------------------------------------------------ 啟動 */
app.classList.remove('panel-open'); // 首屏讓模型佔主視覺；資訊面板由導覽列或 ☰ 打開
setTab('overview'); buildPins(); refreshTargets();
for (const p of partList) { p.op = p.opT; p.hl = p.hlT; }
{ // 開場：從遠處飛入
  const p = PRESETS[0], far = placeCamera(cad(p.target), p.az - 50, 28, 170);
  camera.position.copy(far.pos); controls.target.copy(far.target);
  goOverview(2.8);
}
fillSections();
requestAnimationFrame(loop);
setTimeout(() => $('#loading').classList.add('done'), 500);

// 提供 URL 參數與除錯鉤子（方便截圖與驗證）
window.__avbay = { parts, select, openInner, closeInner, flySph, state, camera, controls, setNose, zoomBy };
{
  const q = new URLSearchParams(location.search);
  if (q.get('inner')) setTimeout(openInner, 100);
  if (q.get('sel')) setTimeout(() => select(q.get('sel')), 150);
  if (q.get('nose')) setNose(true);
  if (q.get('rf')) { state.rf = true; fx.setRF(true); toggleBtn('rf', true); }
}
