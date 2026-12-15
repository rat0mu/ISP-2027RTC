// DOM 介面：側欄分頁、零件說明卡、內部結構視圖的示意圖。
import { META, STATS, SYSTEMS, STACK, INFO, ANTENNAS, LAYERS, PCB_GEOMETRY, PCB_NOTES, DIFFS, LIMITS, SPECS, PRESETS } from './data.js';

const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const table = (rows) => `<table class="kv">${rows.map(([k, v]) => `<tr><th>${esc(k)}</th><td>${esc(v)}</td></tr>`).join('')}</table>`;
const bullets = (l) => `<ul class="bul">${l.map((t) => `<li>${esc(t)}</li>`).join('')}</ul>`;
const docs = (l) => (l && l.length ? `<div class="docs"><span>repo 來源</span>${l.map((d) => `<code>${esc(d)}</code>`).join('')}</div>` : '');

const NAMES = {};
export function setNames(parts) { for (const [id, p] of Object.entries(parts)) NAMES[id] = p.name; }
const nameOf = (id) => NAMES[id] || id;

/* ------------------------------------------------------------------ 側欄分頁 */
function overview() {
  return `
  <section class="hero-card">
    <div class="eyebrow">${esc(META.version)}</div>
    <h1>${esc(META.title)}</h1>
    <p class="lead">台灣盃火箭鼻錐內的航電艙：四層 PCB 堆疊、四顆 18650、列印脊柱與設備艙，以及五支天線，全部收在 Ø132 的鼻錐肩部之內。</p>
    <div class="badge warn">${esc(META.status)}</div>
    <p class="fine">${esc(META.basis)}</p>
  </section>
  <section class="stats">${STATS.map(([n, u, d]) => `<div class="stat"><b>${esc(n)}</b><span>${esc(u)}</span><i>${esc(d)}</i></div>`).join('')}</section>
  <h3>系統組成</h3>
  <section class="systems">${SYSTEMS.map((s) => `<div class="sys" style="--c:${s.color}"><div class="sys-h"><b>${esc(s.name)}</b><em>${esc(s.freq)}</em></div><p>${esc(s.role)}</p><small>${esc(s.hw)}</small></div>`).join('')}</section>
  <h3>快速導覽</h3>
  <section class="chips">${PRESETS.map((p) => `<button class="chip" data-preset="${p.id}">${esc(p.name)}</button>`).join('')}</section>
  <p class="fine">拖曳旋轉 · 右鍵或雙指拖曳平移 · 滾輪縮放 · 點選零件查看說明。</p>`;
}

function stackTab() {
  const rows = [...STACK].reverse();
  return `<h3>由上到下的分層</h3>
  <p class="fine">站位 z 為航電艙自己的座標（原點在艙壁板底面）；換成鼻錐站位要加 5.5。點一列即可在 3D 中選取。</p>
  <section class="layers">${rows.map((r) => `<button class="layer-row" data-part="${r.part}" style="--c:${r.color}"><i></i><div><b>${esc(r.name)}</b><span>${esc(r.note)}</span></div><code>z ${r.z[0]} – ${r.z[1]}</code></button>`).join('')}</section>
  <h3>PCB 疊層（由底部往尖端）</h3>
  ${table([['L1', '備援'], ['L2', '電源'], ['L3', '主系統'], ['L4', '通訊'], ['層距', '13.41 mm（11.81 間隔柱 + 1.6 板厚）'], ['板對板', 'Samtec SFM／TFM，兩臂各一組']])}
  <button class="btn wide" data-action="inner">打開內部結構視圖 →</button>`;
}

function antennaTab() {
  return `<h3>天線配置</h3>
  <p class="fine">共 5 組天線／天線介面。長度與位置為 CAD 佔位值；實際天線型號與 SWR 尚未量測。</p>
  <section class="ants">${ANTENNAS.map((a) => `
    <article class="ant" style="--c:${a.color}" data-part="${a.part}">
      <header><i></i><b>${esc(a.name)}</b><span class="badge ghost">${esc(a.status)}</span></header>
      <div class="role">${esc(a.role)} · ${esc(a.freq)}</div>
      ${table([['位置', a.where], ['尺寸', a.dims], ['饋線', a.feed]])}
    </article>`).join('')}</section>
  <h3>設計重點</h3>
  ${bullets(['主備遙測使用不同頻段：主系統 923 MHz、備援 433 MHz，各有獨立無線電與天線。', '頂面三支軟質天線與 923 MHz 側掛天線分開安裝，拉開與追蹤器天線的距離。', '三支鞭狀天線都裝在列印件上，沒有接地面。', '落海備用天線在鼻錐橫躺漂浮、+Y 朝上時垂直於海面。'])}`;
}

function specsTab() {
  return `<h3>關鍵尺寸</h3>${table(SPECS)}
  <h3>與 CAD v0.12 的差異</h3>${table(DIFFS)}
  <p class="fine">模型 = CAD v0.12 尺寸 + 最新決策。CAD 檔尚未同步，下一版再更新。</p>`;
}

function statusTab() {
  return `<h3>驗證狀態</h3>${bullets(LIMITS)}
  <div class="callout">此網站是概念展示：通過文件檢查、能在瀏覽器顯示，並不代表硬體、韌體或飛行就緒。</div>
  <h3>文件來源</h3>
  <div class="docs wrap">${['docs/architecture.md', 'docs/decisions.md（DEC-001–007）', 'docs/component_selection.md', 'docs/interfaces.md（MECH-001、RF-001／002、COMM-001）', 'mechanical/cad/README.md'].map((d) => `<code>${esc(d)}</code>`).join('')}</div>`;
}

export const TABS = { overview, stack: stackTab, antenna: antennaTab, specs: specsTab, status: statusTab };

export function renderTab(name) { $('#panel-body').innerHTML = TABS[name](); $('#panel-body').scrollTop = 0; }

/* ------------------------------------------------------------------ 零件說明卡 */
export function cardHTML(id) {
  if (LAYERS[id]) return layerCard(id);
  const ant = ANTENNAS.find((a) => a.part === id);
  const info = INFO[id];
  if (ant) {
    return `<article class="card" style="--c:${ant.color}">
      <div class="eyebrow">天線 · ${esc(ant.status)}</div><h2>${esc(ant.name)}</h2>
      <p class="lead">${esc(ant.role)}；${esc(ant.freq)}。</p>
      ${table([['位置', ant.where], ['尺寸', ant.dims], ['饋線／介面', ant.feed]])}
      ${bullets(ant.notes)}
      ${docs(['docs/interfaces.md（RF-001、RF-002）', 'mechanical/cad/README.md'])}
      ${actions(id)}</article>`;
  }
  if (!info) return '';
  const color = (STACK.find((s) => s.part === id) || {}).color || '#111111';
  return `<article class="card" style="--c:${color}">
    <div class="eyebrow">${esc(info.tag)}</div><h2>${esc(nameOf(id))}</h2>
    <div class="badge ghost">${esc(info.status)}</div>
    <p class="lead">${esc(info.summary)}</p>
    ${table(info.specs)}${bullets(info.bullets)}${docs(info.docs)}${actions(id)}</article>`;
}

function actions(id) {
  return `<div class="actions"><button class="btn" data-focus="${id}">⌖ 靠近細節</button><button class="btn ghost" data-action="clear">取消選取</button></div>`;
}

function layerCard(id) {
  const L = LAYERS[id];
  return `<article class="card layer" style="--c:${L.color}">
    <div class="eyebrow">${esc(L.tag)}</div><h2>${esc(nameOf(id))}</h2>
    <div class="badge ghost">${esc(L.status)}</div>
    <p class="lead">${esc(L.summary)}</p>
    <h4>主要內容</h4>${table(L.parts)}
    <h4>連接</h4>${table([L.link, ['射頻', L.rf], ['板間接頭', L.conn], ['板底站位', `z ${L.zStart} – ${(L.zStart + 1.6).toFixed(2)}`]])}
    <h4>PCB 共通結構</h4>${table(PCB_GEOMETRY)}
    ${bullets(PCB_NOTES)}
    ${actions(id)}</article>`;
}

/* ------------------------------------------------------------------ 內部結構視圖：示意圖 */
const NS = 'http://www.w3.org/2000/svg';
const COL = { alu: '#cfd3da', l1: '#ffa94d', l2: '#ff5c7a', l3: '#4da3ff', l4: '#b78bff', cellsB: '#ffa94d', cellsM: '#4da3ff', bay: '#8fa3bd', cap: '#8fa3bd', tray: '#8fa3bd', tracker: '#6dff9a', gps: '#6dff9a', ant433: '#ffa94d', antTrk: '#6dff9a', ant923: '#4da3ff', gnss: '#6dff9a', antRec: '#ff5c7a', cover: '#ff9d4d' };

/** 解決標籤垂直重疊 */
function spread(items, minGap, lo, hi) {
  items.sort((a, b) => a.y - b.y);
  for (let i = 1; i < items.length; i++) if (items[i].y - items[i - 1].y < minGap) items[i].y = items[i - 1].y + minGap;
  const over = items.length ? items[items.length - 1].y - hi : 0;
  if (over > 0) for (let i = items.length - 1; i >= 0; i--) { items[i].y -= over; if (i < items.length - 1 && items[i + 1].y - items[i].y < minGap) items[i].y = items[i + 1].y - minGap; }
  if (items.length && items[0].y < lo) { const d = lo - items[0].y; items.forEach((it) => (it.y += d)); }
  return items;
}

/** 全艙側視示意圖（沿 −X 方向看，水平軸為 Y；垂直軸為 z）。 */
export function fullDiagramSVG() {
  const W = 380, s = 1.08, zTop = 446, cx = 190, top = 16;
  const Y = (z) => top + (zTop - z) * s;
  const X = (y) => cx + y * s;
  const els = [];
  const rect = (part, y0, y1, z0, z1, o = {}) => els.push(`<rect class="seg ${o.cls || ''}" data-part="${part}" x="${X(y0).toFixed(1)}" y="${Y(z1).toFixed(1)}" width="${((y1 - y0) * s).toFixed(1)}" height="${Math.max(2, (z1 - z0) * s).toFixed(1)}" rx="${o.rx ?? 1.5}" fill="${o.fill || COL[part]}" fill-opacity="${o.fo ?? 0.82}" stroke="${o.stroke || COL[part]}" stroke-width="${o.sw ?? 1}"/>`);
  // 鼻錐輪廓（淡）
  const nose = [[0, 66], [80, 66], [80, 70], [100, 69.8], [135, 68.5], [170, 66], [205, 62.3], [240, 57.4], [280, 51.3], [315, 44], [350, 35.5], [385, 25.7], [425, 14.6], [460, 2.3], [465, 0]];
  const pts = (sg) => nose.map(([st, r]) => `${X(sg * (st <= 80 ? 70 : r + 4)).toFixed(1)},${Y(st - 5.5).toFixed(1)}`);
  els.push(`<polyline class="nose-line" points="${pts(-1).join(' ')}"/><polyline class="nose-line" points="${pts(1).join(' ')}"/>`);
  // 結構
  rect('bulkhead', -61, 61, 0, 6, { fill: '#cfd3da' });
  els.push(`<path class="seg-line" d="M${X(-15)},${Y(0)} v${6 * s} a${15 * s},${15 * s} 0 0 0 ${30 * s},0 v${-6 * s}" fill="none" stroke="#cfd3da" stroke-width="3"/>`);
  rect('tray', -14, 14, 6, 156, { fill: '#5b6472', fo: 0.9, stroke: '#8fa3bd' });
  rect('cellsB', -9.25, 9.25, 12, 77, { fill: '#ffa94d', fo: 0.55, rx: 5 });
  rect('cellsM', -9.25, 9.25, 85, 150, { fill: '#4da3ff', fo: 0.55, rx: 5 });
  [P_(16), P_(29.41), P_(42.82), P_(56.23)].forEach(([z], i) => rect(['l1', 'l2', 'l3', 'l4'][i], -55, 55, z, z + 1.6, { fo: 0.95, rx: 1, sw: 0.5, cls: 'pcb' }));
  rect('bay', -40, 40, 110, 272, { fill: 'none', fo: 0, stroke: '#8fa3bd', sw: 3.4, rx: 3 });
  rect('tracker', -28.5, 28.5, 158, 264, { fill: '#6dff9a', fo: 0.16, stroke: '#6dff9a', sw: 1 });
  rect('cap', -40, 40, 269, 276, { fill: '#8fa3bd', fo: 0.9 });
  rect('gnss', -12.5, 12.5, 276, 280, { fill: '#6dff9a', fo: 0.9 });
  // 天線
  const line = (part, y, z0, z1, w = 3) => els.push(`<line class="seg ant" data-part="${part}" x1="${X(y)}" x2="${X(y)}" y1="${Y(z0)}" y2="${Y(z1)}" stroke="${COL[part]}" stroke-width="${w}" stroke-linecap="round"/>`);
  line('ant433', 0, 286, 436); line('antTrk', 14, 286, 366); line('ant923', -45, 152, 232);
  els.push(`<line class="seg ant" data-part="antRec" x1="${X(40)}" x2="${X(66)}" y1="${Y(125)}" y2="${Y(125)}" stroke="${COL.antRec}" stroke-width="4" stroke-linecap="round"/>`);
  // 標籤
  const L = [
    ['ant433', '433 MHz 天線', 380, 'R', X(0) + 4], ['antTrk', '追蹤器 LoRa', 326, 'L', X(14) - 4], ['gnss', 'GNSS 貼片', 278, 'R', X(12.5)],
    ['cap', '頂蓋', 272.5, 'L', X(-40)], ['tracker', '公版追蹤器', 211, 'R', X(28.5)], ['ant923', '923 MHz 天線', 192, 'L', X(-45) - 3],
    ['bay', '設備艙', 135, 'R', X(40)], ['antRec', '落海備用', 125, 'R', X(66)], ['cellsM', '上層電池 → 主', 118, 'L', X(-9.25)],
    ['l4', 'L4 通訊', 57, 'R', X(55)], ['l3', 'L3 主系統', 43.6, 'L', X(-55)], ['l2', 'L2 電源', 30.2, 'R', X(55)], ['l1', 'L1 備援', 16.8, 'L', X(-55)],
    ['cellsB', '下層電池 → 備援', 70, 'L', X(-9.25)], ['bulkhead', '艙壁板', 3, 'R', X(61)],
  ];
  const labels = [];
  for (const side of ['L', 'R']) {
    const group = spread(L.filter((l) => l[3] === side).map(([part, text, z, , ax]) => ({ part, text, y: Y(z), ay: Y(z), ax })), 15, 12, Y(-26) + 4);
    for (const l of group) {
      const tx = side === 'L' ? 8 : W - 8, anchor = side === 'L' ? 'start' : 'end', lx = side === 'L' ? 6 + l.text.length * 11.5 + 12 : W - 8 - l.text.length * 11.5 - 12;
      labels.push(`<g class="lab" data-part="${l.part}"><polyline class="lead-line" points="${lx.toFixed(1)},${l.y.toFixed(1)} ${(side === 'L' ? lx + 8 : lx - 8).toFixed(1)},${l.y.toFixed(1)} ${l.ax.toFixed(1)},${l.ay.toFixed(1)}"/><circle cx="${l.ax.toFixed(1)}" cy="${l.ay.toFixed(1)}" r="2.2" fill="${COL[l.part]}"/><text x="${tx}" y="${(l.y + 4).toFixed(1)}" text-anchor="${anchor}">${esc(l.text)}</text></g>`);
    }
  }
  const H = Y(-26) + 30;
  // 比例尺
  const ruler = [0, 100, 200, 300, 400].map((z) => `<g class="tick"><line x1="${cx - 56 * s - 2}" x2="${cx - 56 * s + 3}" y1="${Y(z)}" y2="${Y(z)}"/></g>`).join('');
  return `<svg viewBox="0 0 ${W} ${H.toFixed(0)}" class="diagram" role="img" aria-label="航電艙全艙分層示意圖">${els.join('')}${ruler}${labels.join('')}<text class="axis" x="${cx}" y="${(H - 6).toFixed(0)}" text-anchor="middle">側視（沿 −X 看）· 水平軸為 Y · 垂直軸為站位 z（mm）</text></svg>`;
}
function P_(z) { return [z]; }

/** PCB 疊構剖面（沿 Y 方向看；水平軸 X，+X 為開口側）。 */
export function pcbDiagramSVG() {
  const W = 440, sx = 2.0, sz = 7.2, cx = 200, top = 26, zMax = 64;
  const X = (x) => cx + x * sx, Y = (z) => top + (zMax - z) * sz;
  const zs = [16, 29.41, 42.82, 56.23], ids = ['l1', 'l2', 'l3', 'l4'];
  const o = [];
  const hex = (x, z0, z1, fill, cls = '') => o.push(`<rect class="${cls}" x="${X(x - 2.9)}" y="${Y(z1)}" width="${5.8 * sx}" height="${(z1 - z0) * sz}" fill="${fill}" stroke="#7a5b1f" stroke-width="0.8"/>`);
  o.push(`<rect data-part="bulkhead" class="seg" x="${X(-61)}" y="${Y(6)}" width="${122 * sx}" height="${6 * sz}" fill="#cfd3da" fill-opacity=".85" stroke="#cfd3da"/>`);
  const holes = [-34.65, 34.65];
  for (const hx of holes) { o.push(`<rect x="${X(hx - 1.5)}" y="${Y(61.5)}" width="${3 * sx}" height="${61.5 * sz}" fill="#9aa2ad"/>`); hex(hx, 6, 16, '#d2a74a'); }
  zs.forEach((z, i) => { if (i) for (const hx of holes) hex(hx, z - 11.81, z, '#d2a74a'); });
  // 接頭：+Y 臂 2×20（前）、−Y 臂 2×10（後）
  for (let i = 0; i < 3; i++) {
    const z0 = zs[i] + 1.6, z1 = zs[i + 1];
    o.push(`<rect x="${X(13 - 9.15)}" y="${Y(z1)}" width="${18.3 * sx}" height="${(z1 - z0) * sz}" fill="#2a2d33" stroke="#555"/>`);
    o.push(`<rect x="${X(13 - 15.5)}" y="${Y(z1)}" width="${31 * sx}" height="${(z1 - z0) * sz}" fill="#17181b" fill-opacity=".92" stroke="#8a8f98" stroke-width=".8"/>`);
    for (let k = 0; k < 9; k++) o.push(`<rect x="${X(13 - 14 + k * 3.5)}" y="${Y(z1) + 1}" width="2" height="${(z1 - z0) * sz - 2}" fill="#e2b94d" fill-opacity=".5"/>`);
  }
  zs.forEach((z, i) => o.push(`<rect class="seg pcb" data-part="${ids[i]}" x="${X(-55)}" y="${Y(z + 1.6)}" width="${110 * sx}" height="${1.6 * sz}" rx="2" fill="${COL[ids[i]]}" stroke="#fff" stroke-opacity=".35"/>`));
  for (const hx of holes) o.push(`<polygon points="${[0, 1, 2, 3, 4, 5].map((k) => `${(X(hx) + 8.8 * Math.cos((k * Math.PI) / 3)).toFixed(1)},${(Y(58.5) + 5.5 * Math.sin((k * Math.PI) / 3)).toFixed(1)}`).join(' ')}" fill="#c5c9cf" stroke="#6a7078"/>`);
  // 尺寸標註
  const dim = (z0, z1, x, text) => `<g class="dim"><line x1="${x}" x2="${x}" y1="${Y(z0)}" y2="${Y(z1)}"/><line x1="${x - 4}" x2="${x + 4}" y1="${Y(z0)}" y2="${Y(z0)}"/><line x1="${x - 4}" x2="${x + 4}" y1="${Y(z1)}" y2="${Y(z1)}"/><text x="${x + 8}" y="${(Y((z0 + z1) / 2) + 4).toFixed(1)}">${text}</text></g>`;
  o.push(dim(16, 17.6, X(60) + 6, '板厚 1.6'), dim(17.6, 29.41, X(60) + 6, '板間 11.81'), dim(6, 16, X(60) + 6, '基座柱 10'));
  // 標籤
  const lab = [['l4', 'L4 通訊', 57.03], ['l3', 'L3 主系統', 43.6], ['l2', 'L2 電源', 30.2], ['l1', 'L1 備援', 16.8], ['bulkhead', '艙壁板 6 mm 鋁', 3]];
  const labs = lab.map(([part, t, z]) => `<g class="lab" data-part="${part}"><polyline class="lead-line" points="${X(-55) - 4},${Y(z)} ${X(-55) - 16},${Y(z)}"/><text x="${X(-55) - 20}" y="${Y(z) + 4}" text-anchor="end">${t}</text></g>`).join('');
  o.push(`<text class="axis" x="${X(0)}" y="${Y(-2) + 16}" text-anchor="middle">側視（沿 Y 看）· +X（開口側）→ · 垂直為 z（mm）</text>`);
  o.push(`<rect x="${X(-55)}" y="${Y(-2) + 26}" width="9" height="9" fill="#17181b" stroke="#e2b94d"/><text class="note" x="${X(-55) + 14}" y="${Y(-2) + 34}">SFM／TFM 2×20（+Y 臂，主系統）；2×10（−Y 臂，備援）在其後</text>`);
  o.push(`<rect x="${X(-55)}" y="${Y(-2) + 42}" width="9" height="9" fill="#d2a74a"/><text class="note" x="${X(-55) + 14}" y="${Y(-2) + 50}">間隔柱（黃銅色）· M3 螺桿 · 螺帽</text>`);
  o.push(`<text class="dim-note" x="${X(-55)}" y="${Y(-2) + 66}">層距 13.41 = 11.81 間隔柱 + 1.6 板厚</text>`);
  return `<svg viewBox="0 0 ${W} ${(Y(-2) + 74).toFixed(0)}" class="diagram pcb" role="img" aria-label="PCB 疊構剖面示意圖">${o.join('')}${labs}</svg>`;
}

/** 系統關聯圖 */
export function flowDiagramSVG() {
  const box = (part, x, y, w, h, t1, t2, c) => `<g class="node" data-part="${part}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" fill="${c}" fill-opacity=".14" stroke="${c}"/><text x="${x + w / 2}" y="${y + 19}" text-anchor="middle" class="t1">${t1}</text><text x="${x + w / 2}" y="${y + 35}" text-anchor="middle" class="t2">${t2}</text></g>`;
  const arrow = (x1, y1, x2, y2, c, dash) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="1.6" ${dash ? 'stroke-dasharray="4 4"' : ''} marker-end="url(#ar)"/>`;
  return `<svg viewBox="0 0 380 470" class="diagram flow" role="img" aria-label="主備系統關聯圖">
    <defs><marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill="#333"/></marker></defs>
    ${box('ant923', 220, 6, 150, 44, '923 MHz 天線', '−Y 面支架', '#4da3ff')}
    ${box('ant433', 10, 6, 150, 44, '433 MHz 天線', '頂蓋 (0, 0)', '#ffa94d')}
    ${box('l4', 220, 84, 150, 46, 'L4 通訊', '923 MHz 無線電（候選）', '#b78bff')}
    ${box('l3', 220, 168, 150, 56, 'L3 主系統', 'STM32F405 · 主感測器 · SD', '#4da3ff')}
    ${box('l1', 10, 168, 150, 56, 'L1 備援', 'STM32L476 · 備援感測器', '#ffa94d')}
    ${box('l2', 100, 270, 180, 50, 'L2 電源', '保護 · 升降壓 · 監測', '#ff5c7a')}
    ${box('cellsM', 220, 366, 150, 50, '上層電池對', '2 × 18650', '#4da3ff')}
    ${box('cellsB', 10, 366, 150, 50, '下層電池對', '2 × 18650', '#ffa94d')}
    ${arrow(295, 84, 295, 52, '#4da3ff')}${arrow(295, 168, 295, 132, '#4da3ff')}${arrow(85, 168, 85, 52, '#ffa94d')}
    <line x1="160" y1="196" x2="220" y2="196" stroke="#333" stroke-width="1.6" marker-start="url(#ar)" marker-end="url(#ar)"/><text x="190" y="186" text-anchor="middle" class="note">COMM-001</text>
    ${arrow(190, 270, 100, 226, '#ff5c7a')}${arrow(190, 270, 300, 226, '#ff5c7a')}
    ${arrow(85, 366, 150, 322, '#ffa94d')}${arrow(295, 366, 230, 322, '#4da3ff')}
    <text x="190" y="446" text-anchor="middle" class="axis">各系統獨立持有 MCU、感測器、無線電與電池；虛線以外為概念連接，細節待確認</text>
    <text x="190" y="460" text-anchor="middle" class="axis">COMM-001：有隔離或限流的互報序列線</text>
  </svg>`;
}

export function innerLeftHTML() {
  return `<div class="inner-head"><div><div class="eyebrow">內部結構視圖</div><h2>分層與結構</h2></div><button class="icon" data-action="close-inner" title="關閉內部結構視圖">✕</button></div>
  <div class="seg-tabs" role="tablist"><button class="on" data-itab="full">全艙分層</button><button data-itab="pcb">PCB 疊構</button><button data-itab="flow">系統關聯</button></div>
  <div class="diagram-wrap" id="diagram-wrap">${fullDiagramSVG()}</div>
  <div class="caption" id="caption"><b>點選示意圖或 3D 模型中的任一層</b><span>滑過標籤可預覽該層的簡短說明；點選後右側顯示完整資料，3D 視圖會高亮該層。</span></div>
  <div class="inner-card" id="inner-card"></div>
  <div class="inner-list" id="inner-list">${['l4', 'l3', 'l2', 'l1'].map((id) => {
    const s = STACK.find((x) => x.part === id);
    return `<button class="layer-row" data-part="${id}" style="--c:${s.color}"><i></i><div><b>${esc(s.name)}</b><span>${esc(s.note)}</span></div></button>`;
  }).join('')}</div>`;
}

const FULL = fullDiagramSVG, PCB = pcbDiagramSVG, FLOW = flowDiagramSVG;
export function setDiagram(kind) { $('#diagram-wrap').innerHTML = { full: FULL, pcb: PCB, flow: FLOW }[kind](); }

export function captionFor(id) {
  if (!id) return null;
  const l = LAYERS[id], s = STACK.find((x) => x.part === id), a = ANTENNAS.find((x) => x.part === id);
  const sub = l ? l.summary : a ? `${a.role}；${a.where}` : INFO[id] ? INFO[id].summary : '';
  return `<b>${esc(nameOf(id))}</b><span>${esc((s && !l ? s.note + '。' : '') + sub)}</span>`;
}

export function innerIntroHTML() {
  return `<article class="card" style="--c:#111111"><div class="eyebrow">內部結構</div><h2>由下往上的 PCB 疊層</h2>
    <p class="lead">四片 Ø110 的馬蹄形 PCB 套在四支 M3 螺桿上，以 11.81 mm 的間隔柱疊起來；中央脊柱穿過每片板的開槽，裡面是四顆 18650。設備艙再往上，放大會公版追蹤器。</p>
    <div class="steps">${['L4 通訊', 'L3 主系統', 'L2 電源', 'L1 備援'].map((t, i) => `<div class="step" style="--c:${['#b78bff', '#4da3ff', '#ff5c7a', '#ffa94d'][i]}"><b>${t}</b></div>`).join('')}</div>
    ${bullets(['點選 3D 模型或左側示意圖中的層次，查看該層元件、連接與介面。', '側蓋與追蹤器已沿 +X 抽出，設備艙與頂蓋沿箭軸抬高，方便看到內部。', '展開動作純為示意；實際拆裝順序與空間需試裝確認。'])}
    <h4>PCB 共通結構</h4>${table(PCB_GEOMETRY)}${bullets(PCB_NOTES)}</article>`;
}
