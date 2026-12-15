// 場景特效：攝影棚地面與混凝土底座、掃描環、RF 示意環。全部為視覺示意，不代表實際場型。
import * as THREE from 'three';
import { rng } from './textures.js';

/** 混凝土：淺灰雜訊加少量孔洞（程序化，無外部圖檔） */
function concreteTexture(seed = 3) {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'), r = rng(seed), img = g.createImageData(256, 256);
  for (let i = 0; i < 256 * 256; i++) { const v = 200 + (r() - 0.5) * 34; img.data.set([v, v, v - 3, 255], i * 4); }
  g.putImageData(img, 0, 0);
  for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(90,90,88,${0.15 + r() * 0.3})`; g.beginPath(); g.arc(r() * 256, r() * 256, 0.6 + r() * 1.8, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function createFX(scene, renderer) {
  const fx = new THREE.Group();
  scene.add(fx);

  /* 攝影棚：透明背景（由頁面提供淺灰底），地面只接陰影，模型放在混凝土底座上 */
  const padY = -3.6;
  const floor = new THREE.Mesh(new THREE.CircleGeometry(80, 64), new THREE.ShadowMaterial({ opacity: 0.16 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = padY - 5.05; floor.receiveShadow = true; floor.name = 'floor';
  fx.add(floor);
  const plinth = new THREE.Mesh(new THREE.BoxGeometry(16, 5, 16), new THREE.MeshStandardMaterial({ color: 0xbdbcb8, roughness: 0.95, metalness: 0, map: concreteTexture(), bumpMap: concreteTexture(7), bumpScale: 0.6 }));
  plinth.position.y = padY - 2.5; plinth.castShadow = true; plinth.receiveShadow = true; plinth.name = 'plinth';
  fx.add(plinth);

  /* 掃描環 */
  const scan = new THREE.Group();
  {
    const m = new THREE.MeshBasicMaterial({ color: 0x111111, transparent: true, opacity: 0.9, toneMapped: false, depthWrite: false });
    scan.add(new THREE.Mesh(new THREE.TorusGeometry(12.5, 0.06, 8, 128), m));
    const disk = new THREE.Mesh(new THREE.CircleGeometry(12.5, 64), new THREE.MeshBasicMaterial({ color: 0x111111, transparent: true, opacity: 0.05, side: THREE.DoubleSide, depthWrite: false }));
    scan.add(disk);
    scan.rotation.x = Math.PI / 2; scan.visible = false;
    fx.add(scan);
  }

  /* RF 示意環 */
  const rf = new THREE.Group(); rf.visible = false; fx.add(rf);
  const rings = [];
  const ringGeo = new THREE.RingGeometry(0.97, 1, 72);
  const sources = []; // { getPos(), color }
  const RING_N = 3;
  function addRFSource(getPos, color) {
    const list = [];
    for (let i = 0; i < RING_N; i++) {
      const m = new THREE.Mesh(ringGeo, new THREE.MeshBasicMaterial({ color: new THREE.Color(color), transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, toneMapped: false }));
      m.rotation.x = -Math.PI / 2; rf.add(m); list.push(m);
    }
    sources.push({ getPos, list, phase: Math.random() });
  }

  const state = { scan: false, rf: false };
  const tmp = new THREE.Vector3();
  function update(t) {
    if (state.scan) {
      const k = (t % 6) / 6, y = -3 + k * 54;
      scan.position.y = y; scan.children[0].material.opacity = Math.sin(k * Math.PI) * 0.95;
    }
    if (state.rf) {
      for (const s of sources) {
        s.getPos(tmp);
        s.list.forEach((m, i) => {
          const k = (((t * 0.28 + s.phase + i / RING_N) % 1) + 1) % 1;
          m.position.copy(tmp); m.scale.setScalar(1.5 + k * 34);
          m.material.opacity = Math.pow(1 - k, 1.6) * 0.6;
        });
      }
    }
  }
  return {
    group: fx, update, addRFSource, padY,
    setScan(on) { state.scan = on; scan.visible = on; },
    setRF(on) { state.rf = on; rf.visible = on; },
  };
}
