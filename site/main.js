// MoneyTrail landing page: three small Three.js scenes (hero coin, agents relay, 3D chart).
// Each scene renders only while on screen; reduced motion renders single still frames.
import * as THREE from 'three';

const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = innerWidth < 700;
if (document.documentElement.classList.contains('nogl')) throw new Error('no WebGL: flat fallback shown');

const scenes = [];
function makeScene(host, fov = 35) {
  const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  host.prepend(renderer.domElement);
  renderer.domElement.setAttribute('aria-hidden', 'true');
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, 1, .1, 100);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xc7d2fe, 1.6));
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(3, 5, 6); scene.add(key);
  const S = {host, renderer, scene, camera, visible: false, update: () => {}, fit: () => {}};
  S.resize = () => { const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); camera.aspect = w / h; S.fit(w / h); camera.updateProjectionMatrix(); S.draw(0); };
  S.draw = t => { S.update(t); renderer.render(scene, camera); };
  new IntersectionObserver(([e]) => { S.visible = e.isIntersecting; if (S.visible) S.draw(performance.now() / 1000); }, {rootMargin: '100px'}).observe(host);
  scenes.push(S);
  return S;
}

function canvasTex(w, h, paint) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; paint(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const faceTex = () => canvasTex(512, 512, (g, w) => {
  const r = g.createRadialGradient(w * .38, w * .32, 20, w / 2, w / 2, w / 2);
  r.addColorStop(0, '#818cf8'); r.addColorStop(.6, '#4f46e5'); r.addColorStop(1, '#3730a3');
  g.fillStyle = r; g.fillRect(0, 0, w, w);
  g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, w / 2, w * .4, 0, 7); g.stroke();
  g.translate(w / 2, w / 2);
  g.fillStyle = '#fff'; g.font = `800 ${w * .5}px Inter, system-ui, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('₹', 0, w * .03);
});

/* ---------- 1. hero: glossy coin + falling coins and notes ---------- */
{
  const S = makeScene(document.getElementById('hero3d'));
  S.camera.position.set(0, 0, 9);
  const gold = new THREE.MeshStandardMaterial({color: 0xf59e0b, metalness: .55, roughness: .28});
  // coin = gold rim + two textured discs (discs keep the ₹ upright and unmirrored on both sides)
  const holder = new THREE.Group(), face = new THREE.MeshStandardMaterial({map: faceTex(false), metalness: .2, roughness: .35, emissive: 0x312e81, emissiveIntensity: .25});
  const rimMesh = new THREE.Mesh(new THREE.CylinderGeometry(1.55, 1.55, .26, 96, 1, true), gold); rimMesh.rotation.x = Math.PI / 2;
  const f1 = new THREE.Mesh(new THREE.CircleGeometry(1.55, 96), face), f2 = f1.clone(); f1.position.z = .13; f2.position.z = -.13; f2.rotation.y = Math.PI;
  holder.add(rimMesh, f1, f2); S.scene.add(holder);
  const rim = new THREE.PointLight(0xa5b4fc, 30, 12); rim.position.set(-3, 2, 3); S.scene.add(rim);

  const N = small ? 14 : 34, dummy = new THREE.Object3D();
  const coins = new THREE.InstancedMesh(new THREE.CylinderGeometry(.22, .22, .05, 32), gold, N);
  const notes = new THREE.InstancedMesh(new THREE.BoxGeometry(.62, .3, .02), new THREE.MeshStandardMaterial({color: 0x4ade80, roughness: .7, transparent: true, opacity: .85}), Math.ceil(N / 2));
  S.scene.add(coins, notes);
  const drops = Array.from({length: N + Math.ceil(N / 2)}, (_, i) => ({mesh: i < N ? coins : notes, i: i < N ? i : i - N,
    x: (Math.random() - .5) * 11, y: Math.random() * 10 - 5, z: -1.5 - Math.random() * 4, sp: .35 + Math.random() * .5, r: Math.random() * 6, rs: (Math.random() - .5) * 2}));

  let mx = 0, my = 0;
  addEventListener('pointermove', e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; }, {passive: true});
  let last = 0;
  S.fit = a => { S.camera.position.z = a < .9 ? 11 : 9; };
  S.update = t => {
    const dt = Math.min(.05, t - last || 0); last = t;
    holder.rotation.y += ((reduce ? .5 : t * .6) + mx * .8 - holder.rotation.y) * (reduce ? 1 : .08);
    holder.rotation.x += (my * .5 - holder.rotation.x) * .08;
    holder.position.y = reduce ? 0 : Math.sin(t * 1.2) * .12;
    for (const d of drops) {
      if (!reduce) { d.y -= d.sp * dt; d.r += d.rs * dt; if (d.y < -5.5) { d.y = 5.5; d.x = (Math.random() - .5) * 11; } }
      dummy.position.set(d.x, d.y, d.z); dummy.rotation.set(d.r, d.r * .7, d.r * .3); dummy.updateMatrix(); d.mesh.setMatrixAt(d.i, dummy.matrix);
    }
    coins.instanceMatrix.needsUpdate = notes.instanceMatrix.needsUpdate = true;
  };
}

/* ---------- 2. agents relay: four glass cards, lines, travelling light ---------- */
{
  const host = document.getElementById('agents3d'), S = makeScene(host, 30);
  const names = ['Intake', 'Categorise', 'Records & Tax', 'Communicate'], gap = 3.1, xs = names.map((_, i) => (i - 1.5) * gap);
  const cards = names.map((n, i) => {
    const front = new THREE.MeshBasicMaterial({map: canvasTex(512, 384, (g, w, h) => {
      g.fillStyle = '#eef2ff'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffffff'; g.fillRect(8, 8, w - 16, h - 16);
      g.fillStyle = '#4f46e5'; g.beginPath(); g.roundRect(48, 52, 92, 92, 24); g.fill();
      g.fillStyle = '#fff'; g.font = '700 56px Inter, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(i + 1, 94, 100);
      g.fillStyle = '#111827'; g.textAlign = 'left'; g.font = '700 50px Inter, system-ui, sans-serif'; g.fillText(n, 48, 230);
      g.fillStyle = '#6b7280'; g.font = '500 30px Inter, system-ui, sans-serif'; g.fillText(i === 2 ? 'fixed code · no AI' : 'AI agent', 48, 296);
    }), toneMapped: false});
    const side = new THREE.MeshPhysicalMaterial({color: 0x6366f1, roughness: .2, metalness: .1, clearcoat: 1, transparent: true, opacity: .9});
    const m = new THREE.Mesh(new THREE.BoxGeometry(2.3, 1.72, .14), [side, side, side, side, front, side]);
    m.position.x = xs[i]; S.scene.add(m); return m;
  });
  const lineMat = new THREE.LineBasicMaterial({color: 0x818cf8, transparent: true, opacity: .7});
  S.scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(xs.map(x => new THREE.Vector3(x, -1.25, 0))), lineMat));
  xs.forEach(x => S.scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x, -.86, 0), new THREE.Vector3(x, -1.25, 0)]), lineMat)));
  const packet = new THREE.Mesh(new THREE.SphereGeometry(.13, 24, 16), new THREE.MeshBasicMaterial({color: 0xf59e0b}));
  const halo = new THREE.Mesh(new THREE.SphereGeometry(.3, 24, 16), new THREE.MeshBasicMaterial({color: 0xfde68a, transparent: true, opacity: .35}));
  packet.add(halo); S.scene.add(packet);

  const domCards = [...document.querySelectorAll('.agent')];
  let active = -1;
  const setActive = i => { active = i; domCards.forEach((c, j) => c.classList.toggle('on', j === i)); if (reduce || !S.visible) S.draw(performance.now() / 1000); };
  domCards.forEach((c, i) => { c.addEventListener('pointerenter', () => setActive(i)); c.addEventListener('pointerleave', () => setActive(-1)); });
  const ray = new THREE.Raycaster(), p = new THREE.Vector2();
  host.addEventListener('pointermove', e => { const r = host.getBoundingClientRect(); p.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1); ray.setFromCamera(p, S.camera);
    const hit = ray.intersectObjects(cards)[0]; const i = hit ? cards.indexOf(hit.object) : -1; if (i !== active) setActive(i); host.style.cursor = i < 0 ? '' : 'default'; });
  host.addEventListener('pointerleave', () => setActive(-1));

  S.fit = a => { S.camera.position.set(0, .15, (gap * 4 / 2 + .4) / Math.tan(THREE.MathUtils.degToRad(15)) / Math.min(a, 2.6) * .98); };
  S.update = t => {
    const r = host.getBoundingClientRect(), prog = THREE.MathUtils.clamp((innerHeight - r.top) / (innerHeight + r.height * .4), 0, 1); // 0 → 1 while the section scrolls through
    packet.position.set(xs[0] + (xs[3] - xs[0]) * prog, -1.25, 0);
    halo.scale.setScalar(reduce ? 1 : 1 + Math.sin(t * 4) * .2);
    const lit = Math.min(3, Math.floor(prog * 3.999));
    cards.forEach((c, i) => {
      const on = i === active || (active < 0 && i === lit);
      c.position.y = (reduce ? 0 : Math.sin(t * 1.3 + i) * .08) + (on ? .12 : 0);
      c.rotation.y = reduce ? 0 : Math.sin(t * .6 + i) * .12;
      c.scale.setScalar(THREE.MathUtils.lerp(c.scale.x, on ? 1.08 : 1, reduce ? 1 : .15));
      c.material[0].emissive.setHex(on ? 0x4f46e5 : 0); c.material[0].emissiveIntensity = on ? .6 : 0;
    });
  };
  if (reduce) addEventListener('scroll', () => S.visible && S.draw(0), {passive: true});
}

/* ---------- 3. 3D bar chart: money in vs spending, grows when seen ---------- */
{
  const host = document.getElementById('chart3d'), S = makeScene(host, 32), data = window.MT_CHART, max = 107410;
  const g = new THREE.Group(); S.scene.add(g);
  const mIn = new THREE.MeshStandardMaterial({color: 0x4f46e5, roughness: .35, metalness: .1}), mOut = new THREE.MeshStandardMaterial({color: 0xc7d2fe, roughness: .5});
  const box = new THREE.BoxGeometry(.42, 1, .42); box.translate(0, .5, 0);
  const bars = [];
  data.forEach(([m, a, b], i) => {
    const x = (i - 3.5) * 1.15;
    [[a, mIn, -.24], [b, mOut, .24]].forEach(([v, mat, dx]) => { const bar = new THREE.Mesh(box, mat); bar.position.set(x + dx, 0, 0); bar.userData.h = v / max * 3.2; bar.scale.y = .001; g.add(bar); bars.push(bar); });
    const label = new THREE.Sprite(new THREE.SpriteMaterial({map: canvasTex(128, 64, (c, w, h) => { c.fillStyle = '#6b7280'; c.font = '600 34px Inter, system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(m, w / 2, h / 2); })}));
    label.scale.set(.8, .4, 1); label.position.set(x, -.35, .6); g.add(label);
  });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(10.4, 2.2), new THREE.MeshBasicMaterial({color: 0xe0e7ff}));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -.01; g.add(floor);
  g.position.y = -1.3;
  let start = null;
  S.fit = a => { const z = 4.5 / (Math.tan(THREE.MathUtils.degToRad(16)) * a) + 1; S.camera.position.set(0, z * .38, z); S.camera.lookAt(0, .3, 0); }; // fit the 8 month pairs to the width
  S.update = t => {
    if (start === null && S.visible) start = t;
    const k = reduce ? 1 : start === null ? 0 : THREE.MathUtils.clamp((t - start) / 1.4, 0, 1);
    bars.forEach((b, i) => { const e = THREE.MathUtils.clamp(k * 1.6 - i * .04, 0, 1); b.scale.y = Math.max(.001, b.userData.h * (1 - Math.pow(1 - e, 3))); });
    g.rotation.y = reduce ? -.25 : -.25 + Math.sin(t * .35) * .12;
  };
}

/* ---------- loop ---------- */
const sizeAll = () => scenes.forEach(s => s.resize());
addEventListener('resize', sizeAll); sizeAll();
if (!reduce) (function loop() { const t = performance.now() / 1000; scenes.forEach(s => s.visible && s.draw(t)); requestAnimationFrame(loop); })();
else setTimeout(() => scenes.forEach(s => s.draw(0)), 50);
