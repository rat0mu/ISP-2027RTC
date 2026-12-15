// 程序化貼圖：全部在瀏覽器內以 canvas 產生，不依賴外部圖檔。
import * as THREE from 'three';

export function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function canvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return [c, c.getContext('2d')];
}

function tex(c, { srgb = true, repeat = false, aniso = 8 } = {}) {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = aniso;
  return t;
}

/** PCB 阻焊層 + 走線 + 絲印，涵蓋 110 × 110 mm。走線為裝飾性示意，不是實際佈線。 */
export function makePCBTextures({ base, trace, silk = [], seed = 1, accent = '#38e1ff' }) {
  const N = 1024;
  const [c, g] = canvas(N, N);
  const [e, ge] = canvas(N, N);
  const [r, gr] = canvas(N, N);
  g.fillStyle = base; g.fillRect(0, 0, N, N);
  ge.fillStyle = '#000'; ge.fillRect(0, 0, N, N);
  gr.fillStyle = '#7a7a7a'; gr.fillRect(0, 0, N, N);
  const rand = rng(seed);
  // 底噪
  const img = g.getImageData(0, 0, N, N);
  for (let i = 0; i < img.data.length; i += 4) {
    const n = (rand() - 0.5) * 10;
    img.data[i] += n; img.data[i + 1] += n; img.data[i + 2] += n;
  }
  g.putImageData(img, 0, 0);
  // 地平面網格
  g.globalAlpha = 0.07; g.fillStyle = '#fff';
  for (let y = 0; y < N; y += 14) for (let x = (y / 14) % 2 ? 7 : 0; x < N; x += 14) g.fillRect(x, y, 3, 3);
  g.globalAlpha = 1;
  // 走線（曼哈頓式折線）
  const traces = [];
  for (let i = 0; i < 260; i++) {
    let x = Math.floor(rand() * 64) * 16, y = Math.floor(rand() * 64) * 16;
    const pts = [[x, y]];
    const segs = 2 + Math.floor(rand() * 4);
    let horiz = rand() < 0.5;
    for (let s = 0; s < segs; s++) {
      const len = (2 + Math.floor(rand() * 10)) * 16 * (rand() < 0.5 ? -1 : 1);
      if (horiz) x += len; else y += len;
      x = Math.max(8, Math.min(N - 8, x)); y = Math.max(8, Math.min(N - 8, y));
      pts.push([x, y]); horiz = !horiz;
    }
    traces.push({ pts, w: rand() < 0.15 ? 5 : 2.4 });
  }
  const draw = (ctx, col, alpha, wMul = 1) => {
    ctx.strokeStyle = col; ctx.fillStyle = col; ctx.globalAlpha = alpha; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    for (const t of traces) {
      ctx.lineWidth = t.w * wMul; ctx.beginPath();
      t.pts.forEach(([px, py], k) => (k ? ctx.lineTo(px, py) : ctx.moveTo(px, py))); ctx.stroke();
      const [sx, sy] = t.pts[0], [ex, ey] = t.pts[t.pts.length - 1];
      for (const [px, py] of [[sx, sy], [ex, ey]]) { ctx.beginPath(); ctx.arc(px, py, t.w * 1.5 * wMul, 0, 7); ctx.fill(); }
    }
    ctx.globalAlpha = 1;
  };
  draw(g, trace, 0.55);
  draw(ge, accent, 0.9);
  // 通孔
  for (let i = 0; i < 380; i++) {
    const x = rand() * N, y = rand() * N;
    g.fillStyle = '#d9b45a'; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill();
    g.fillStyle = '#10131a'; g.beginPath(); g.arc(x, y, 1.6, 0, 7); g.fill();
    ge.fillStyle = accent; ge.globalAlpha = 0.5; ge.beginPath(); ge.arc(x, y, 3.4, 0, 7); ge.fill(); ge.globalAlpha = 1;
  }
  // 粗糙度：線路處較光滑
  draw(gr, '#2a2a2a', 0.8);
  // 絲印
  g.fillStyle = 'rgba(245,245,240,0.92)'; g.textBaseline = 'middle';
  for (const s of silk) {
    g.font = `${s.bold ? 'bold ' : ''}${s.size}px "Courier New", monospace`;
    g.save(); g.translate(s.x, s.y); g.rotate(((s.rot || 0) * Math.PI) / 180); g.fillText(s.text, 0, 0); g.restore();
  }
  // 板緣線
  g.strokeStyle = 'rgba(245,245,240,0.5)'; g.lineWidth = 3; g.beginPath(); g.arc(N / 2, N / 2, N / 2 - 6, 0, 7); g.stroke();
  const map = tex(c), em = tex(e), ro = tex(r, { srgb: false });
  // ExtrudeGeometry 的蓋面 UV 是 (x, y) mm → 將 110 mm 對應到 0..1
  for (const t of [map, em, ro]) { t.repeat.set(1 / 110, 1 / 110); t.offset.set(0.5, 0.5); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; }
  return { map, emissiveMap: em, roughnessMap: ro };
}

/** 3D 列印層紋凹凸：v 方向為 z（mm），每 1.2 mm 一層。 */
export function makeLayerBump() {
  const [c, g] = canvas(8, 64);
  const grad = g.createLinearGradient(0, 0, 0, 64);
  grad.addColorStop(0, '#111'); grad.addColorStop(0.25, '#eee'); grad.addColorStop(0.55, '#fff'); grad.addColorStop(1, '#111');
  g.fillStyle = grad; g.fillRect(0, 0, 8, 64);
  const t = tex(c, { srgb: false, repeat: true });
  t.repeat.set(1, 1 / 1.2);
  return t;
}

/** 單色雜訊，用來打破過於均勻的表面。 */
export function makeNoise(size = 256, base = 128, amp = 60, seed = 7, repeat = 1) {
  const [c, g] = canvas(size, size);
  const rand = rng(seed);
  const img = g.createImageData(size, size);
  for (let i = 0; i < img.data.length; i += 4) {
    const v = base + (rand() - 0.5) * amp * 2;
    img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = tex(c, { srgb: false, repeat: true });
  t.repeat.set(repeat, repeat);
  return t;
}

/** 拉絲鋁：細長的水平條紋，當作 roughnessMap。 */
export function makeBrushed(seed = 3) {
  const [c, g] = canvas(512, 512);
  const rand = rng(seed);
  g.fillStyle = '#6a6a6a'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) {
    const y = rand() * 512, x = rand() * 512, l = 40 + rand() * 260, v = 70 + rand() * 90;
    g.strokeStyle = `rgb(${v},${v},${v})`; g.globalAlpha = 0.35; g.lineWidth = 0.6 + rand();
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y + (rand() - 0.5) * 2); g.stroke();
  }
  const t = tex(c, { srgb: false, repeat: true });
  t.repeat.set(1 / 60, 1 / 60);
  return t;
}

/** 18650 電池包膜貼圖。 */
export function makeCellWrap() {
  const [c, g] = canvas(512, 256);
  g.fillStyle = '#143a74'; g.fillRect(0, 0, 512, 256);
  const grad = g.createLinearGradient(0, 0, 512, 0);
  grad.addColorStop(0, 'rgba(255,255,255,0.0)'); grad.addColorStop(0.5, 'rgba(255,255,255,0.10)'); grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad; g.fillRect(0, 0, 512, 256);
  g.fillStyle = '#e9edf5'; g.font = 'bold 54px Arial'; g.textBaseline = 'middle';
  g.fillText('18650', 28, 90); g.font = '28px Arial'; g.fillText('Li-ion  3.6 V', 28, 150);
  g.fillStyle = '#ffb02e'; g.fillRect(0, 196, 512, 14);
  g.fillStyle = '#e9edf5'; g.font = '22px Arial'; g.fillText('(+)', 460, 40);
  return tex(c);
}

/** 全像平台：同心圓、刻度與方位文字。 */
export function makePadTexture() {
  const N = 2048, [c, g] = canvas(N, N);
  g.translate(N / 2, N / 2);
  g.strokeStyle = '#3fd8ff'; g.fillStyle = '#3fd8ff';
  const ring = (r, w, a, dash) => { g.globalAlpha = a; g.lineWidth = w; g.setLineDash(dash || []); g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); };
  ring(980, 5, 0.9); ring(930, 2, 0.5); ring(700, 2, 0.35, [18, 14]); ring(460, 2, 0.35); ring(230, 2, 0.35, [4, 10]);
  g.setLineDash([]);
  for (let i = 0; i < 360; i += 2) {
    const a = (i * Math.PI) / 180, major = i % 10 === 0, r0 = major ? 905 : 925;
    g.globalAlpha = major ? 0.9 : 0.45; g.lineWidth = major ? 4 : 2;
    g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); g.lineTo(Math.cos(a) * 960, Math.sin(a) * 960); g.stroke();
  }
  g.globalAlpha = 0.9; g.font = 'bold 34px "Courier New", monospace'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 0; i < 360; i += 30) {
    const a = ((i - 90) * Math.PI) / 180;
    g.fillText(String(i).padStart(3, '0'), Math.cos(a) * 855, Math.sin(a) * 855);
  }
  g.globalAlpha = 0.25; g.lineWidth = 2;
  g.beginPath(); g.moveTo(-980, 0); g.lineTo(980, 0); g.moveTo(0, -980); g.lineTo(0, 980); g.stroke();
  const t = tex(c); t.anisotropy = 16;
  return t;
}
