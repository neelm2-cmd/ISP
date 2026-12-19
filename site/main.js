// MoneyTrail landing page: three small Three.js scenes (hero money-flow scene, agents relay, 3D chart).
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
/* ---------- 1. hero: money-flow scene (bank cards → hub → ledger, tax document, chart) ---------- */
if (document.getElementById('hero3d')) {
  const host = document.getElementById('hero3d'), S = makeScene(host, 30);
  S.scene.children.forEach(l => { if (l.isLight) l.intensity *= .55; }); // dark scene: softer light
  const C = {indigo: 0x4f46e5, lilac: 0x818cf8, green: 0x4ade80, gold: 0xf59e0b, navy: 0x1e1b4b};
  const world = new THREE.Group(); S.scene.add(world);
  const glowTex = canvasTex(128, 128, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.25, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); });
  const glow = (color, size, opacity = .8) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({map: glowTex, color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false})); s.scale.set(size, size, 1); return s; };
  const panel = (w, h, d, paint, edge = C.lilac) => { // rounded-looking glass slab with a painted top
    const tex = canvasTex(512, Math.round(512 * h / w), paint);
    const side = new THREE.MeshStandardMaterial({color: edge, emissive: edge, emissiveIntensity: .35, roughness: .3, transparent: true, opacity: .9});
    const top = new THREE.MeshBasicMaterial({map: tex, toneMapped: false});
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, d, h), [side, side, top, side, side, side]); return m;
  };
  const rr = (g, x, y, w, h, r, f) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = f; g.fill(); };
  const bank = (g, x, y, s, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(x, y - s * .55); g.lineTo(x + s * .6, y - s * .2); g.lineTo(x - s * .6, y - s * .2); g.fill(); for (let i = -2; i <= 2; i++) g.fillRect(x + i * s * .22 - s * .05, y - s * .15, s * .1, s * .45); g.fillRect(x - s * .6, y + s * .32, s * 1.2, s * .1); };

  // floor glow + hub ring
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.MeshBasicMaterial({map: glowTex, color: 0x6366f1, transparent: true, opacity: .45, depthWrite: false})); // soft round glow, no hard edge
  floor.rotation.x = -Math.PI / 2; floor.position.y = -.02; world.add(floor);
  const hub = new THREE.Group(); world.add(hub);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(.75, .07, 16, 80), new THREE.MeshBasicMaterial({color: C.lilac, toneMapped: false})); ring.rotation.x = Math.PI / 2; ring.position.y = .12;
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(1.05, .025, 12, 80), new THREE.MeshBasicMaterial({color: C.green, transparent: true, opacity: .7, toneMapped: false})); ring2.rotation.x = Math.PI / 2; ring2.position.y = .05;
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(.68, .78, .18, 64), new THREE.MeshStandardMaterial({color: C.navy, emissive: C.indigo, emissiveIntensity: .5, roughness: .4})); disc.position.y = .05;
  const hubGlow = glow(C.lilac, 3.2, .55); hubGlow.position.y = .25;
  hub.add(disc, ring, ring2, hubGlow);

  // three bank-account cards stacked above the hub
  const cardCols = ['#4f46e5', '#22c55e', '#6366f1'], cards = cardCols.map((col, i) => {
    const m = panel(2.3, 1.35, .09, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, col); gr.addColorStop(1, '#1e1b4b'); rr(g, 0, 0, w, h, 34, gr);
      bank(g, 80, 96, 70, '#ffffff'); rr(g, 150, 70, 220, 22, 11, 'rgba(255,255,255,.85)'); rr(g, 150, 108, 150, 16, 8, 'rgba(255,255,255,.45)'); rr(g, 60, h - 70, w - 120, 14, 7, 'rgba(255,255,255,.25)'); rr(g, w - 120, h - 112, 60, 30, 10, '#4ade80'); }, i === 1 ? C.green : C.lilac);
    m.position.set(-.2 + i * .12, 1.35 + i * .42, -.3 + i * .05); m.rotation.y = .18; world.add(m); return m;
  });

  // ledger panel (front left): UPI / NEFT / card rows
  const ledger = panel(2.1, 1.7, .08, (g, w, h) => { rr(g, 0, 0, w, h, 30, '#151338'); const dots = ['#4ade80', '#818cf8', '#4ade80', '#f59e0b'];
    dots.forEach((d, i) => { const y = 70 + i * 92; g.fillStyle = d; g.beginPath(); g.arc(64, y, 20, 0, 7); g.fill(); rr(g, 104, y - 12, 220 - i * 25, 22, 11, 'rgba(255,255,255,.75)'); rr(g, w - 130, y - 12, 80, 22, 11, d); }); });
  ledger.position.set(-2.3, .25, 1.1); ledger.rotation.set(-.05, .25, 0); world.add(ledger);

  // tax document (right) with a green check badge
  const doc = panel(1, 1.3, .05, (g, w, h) => { rr(g, 0, 0, w, h, 26, '#f8fafc'); bank(g, w / 2, 150, 120, '#4f46e5'); [270, 320, 370, 420].forEach((y, i) => rr(g, 70, y, w - 140 - i * 40, 20, 10, '#c7d2fe')); }, 0xe0e7ff);
  doc.position.set(2.35, .8, .35); doc.rotation.set(Math.PI / 2 - .25, 0, -.25); world.add(doc);
  const badge = new THREE.Sprite(new THREE.SpriteMaterial({map: canvasTex(128, 128, (g, w) => { g.fillStyle = '#22c55e'; g.beginPath(); g.moveTo(w / 2, 8); g.lineTo(w - 14, 28); g.lineTo(w - 18, 76); g.quadraticCurveTo(w / 2, 124, 18, 76); g.lineTo(14, 28); g.closePath(); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath(); g.moveTo(38, 64); g.lineTo(56, 82); g.lineTo(92, 44); g.stroke(); }), toneMapped: false}));
  badge.scale.set(.55, .55, 1); badge.position.set(2.7, .45, .75); world.add(badge);

  // chart icon (top right)
  const chart = new THREE.Sprite(new THREE.SpriteMaterial({map: canvasTex(128, 128, (g) => { rr(g, 4, 4, 120, 120, 26, 'rgba(79,70,229,.35)'); [[24, 70], [52, 50], [80, 28]].forEach(([x, y]) => rr(g, x, y, 22, 100 - y, 6, '#4ade80')); }), toneMapped: false}));
  chart.scale.set(.7, .7, 1); chart.position.set(2.6, 2.6, -.6); world.add(chart);

  // glowing flow lines from the hub, with light dots travelling along them
  const hubPt = new THREE.Vector3(0, .15, 0), lineMat = new THREE.MeshBasicMaterial({color: C.lilac, transparent: true, opacity: .55, toneMapped: false});
  const routes = [[hubPt, new THREE.Vector3(-1.2, .1, .9), new THREE.Vector3(-1.85, .2, 1.05)], [hubPt, new THREE.Vector3(1.3, .1, .6), new THREE.Vector3(2.1, .3, .55)],
    [hubPt, new THREE.Vector3(1.6, 1.2, -.4), new THREE.Vector3(2.45, 2.4, -.55)], [new THREE.Vector3(-1.5, .1, -1.6), new THREE.Vector3(-.8, .1, -.7), hubPt], [new THREE.Vector3(.1, 1.25, -.2), new THREE.Vector3(.05, .7, -.1), hubPt]]
    .map(p => new THREE.CatmullRomCurve3(p));
  routes.forEach(c => world.add(new THREE.Mesh(new THREE.TubeGeometry(c, 48, .018, 6, false), lineMat)));
  const packets = [];
  routes.forEach((c, i) => { for (let k = 0; k < 2; k++) { const g = glow(i % 2 ? C.green : C.gold, .38, 1); const dot = new THREE.Mesh(new THREE.SphereGeometry(.04, 10, 8), new THREE.MeshBasicMaterial({color: 0xffffff})); g.add(dot); world.add(g); packets.push({g, c, o: k / 2 + i * .13}); } });

  // stars
  const starGeo = new THREE.BufferGeometry(), n = small ? 120 : 260, pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) pos.set([(Math.random() - .5) * 24, Math.random() * 10 - 2, -4 - Math.random() * 8], i * 3);
  starGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  S.scene.add(new THREE.Points(starGeo, new THREE.PointsMaterial({color: 0xa5b4fc, size: .04, transparent: true, opacity: .6})));

  let mx = 0, my = 0;
  addEventListener('pointermove', e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; }, {passive: true});
  S.fit = a => { const d = a < .9 ? 15.5 : 12.5; S.camera.position.set(d * .62, d * .52, d * .62); S.camera.lookAt(0, 1, 0); world.position.x = a < .9 ? 0 : .2; };
  S.update = t => {
    world.rotation.y += ((reduce ? -.35 : -.35 + Math.sin(t * .25) * .18) + mx * .35 - world.rotation.y) * (reduce ? 1 : .05);
    world.rotation.x += (my * .08 - world.rotation.x) * .05;
    cards.forEach((c, i) => c.position.y = 1.35 + i * .42 + (reduce ? 0 : Math.sin(t * 1.4 + i * .9) * .06));
    ledger.position.y = .25 + (reduce ? 0 : Math.sin(t * 1.1) * .05); doc.position.y = .8 + (reduce ? 0 : Math.sin(t * 1.2 + 1) * .07); badge.position.y = doc.position.y - .38;
    chart.position.y = 2.6 + (reduce ? 0 : Math.sin(t * 1.5 + 2) * .08);
    const pulse = reduce ? 1 : 1 + Math.sin(t * 2.2) * .08; ring.scale.setScalar(pulse); ring2.scale.setScalar(2 - pulse); hubGlow.material.opacity = .45 + (pulse - 1) * 2;
    packets.forEach(p => { const u = reduce ? p.o % 1 : (t * .28 + p.o) % 1; p.g.position.copy(p.c.getPointAt(u)); p.g.material.opacity = Math.sin(u * Math.PI); });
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

/* ---------- 4. scroll zoom: a twisting ring of tiles; scrolling pulls back to circle the agents, then closes in on the ₹ coin ---------- */
if (document.getElementById('zoom3d') && !reduce) {
  const S = makeScene(document.getElementById('zoom3d'), 40), L = THREE.MathUtils;
  S.scene.children.forEach(l => { if (l.isLight) l.intensity *= .8; });
  const ring = new THREE.Group(); S.scene.add(ring);
  const N = 72, R = 3.2, geo = new THREE.BoxGeometry(.12, 1.25, .55);
  const white = new THREE.MeshStandardMaterial({color: 0xf5f6ff, roughness: .35, metalness: .05}), indigo = new THREE.MeshStandardMaterial({color: 0x818cf8, roughness: .3, emissive: 0x4f46e5, emissiveIntensity: .35}), green = new THREE.MeshStandardMaterial({color: 0x4ade80, roughness: .3, emissive: 0x166534, emissiveIntensity: .3});
  const tiles = [];
  for (let i = 0; i < N; i++) {
    const a = i / N * Math.PI * 2, pivot = new THREE.Group(); pivot.rotation.z = a; ring.add(pivot);
    const m = new THREE.Mesh(geo, i % 12 === 0 ? green : i % 4 === 0 ? indigo : white); m.position.x = R; pivot.add(m); tiles.push(m);
  }
  const coin = new THREE.Group(); S.scene.add(coin);
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(.95, .95, .2, 64), new THREE.MeshStandardMaterial({color: 0x4f46e5, roughness: .25, metalness: .35, emissive: 0x312e81, emissiveIntensity: .4}));
  disc.rotation.x = Math.PI / 2; coin.add(disc);
  const face = new THREE.Sprite(new THREE.SpriteMaterial({map: canvasTex(256, 256, (c, w, h) => { c.strokeStyle = '#fff'; c.lineWidth = 20; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); // ₹ drawn as lines so no font can clip it
c.moveTo(78, 62); c.lineTo(178, 62); c.moveTo(78, 104); c.lineTo(178, 104);
c.moveTo(78, 62); c.lineTo(112, 62); c.bezierCurveTo(170, 62, 170, 146, 112, 146); c.lineTo(84, 146); c.lineTo(168, 210); c.stroke(); }), toneMapped: false}));
  face.material.depthTest = false; face.renderOrder = 2; // the tilting coin must never hide the ₹
  face.scale.set(1.25, 1.25, 1); face.position.z = .12; coin.add(face);
  let aspect = 1;
  S.fit = a => { aspect = a; };
  S.update = t => {
    const p = window.MT_ZOOM || 0, e = x => x * x * (3 - 2 * x), k = (a, b) => e(L.clamp((p - a) / (b - a), 0, 1));
    const out = k(0, .32), close = k(.68, .95);
    const fitD = R / ((aspect < 1 ? .66 : .78) * Math.tan(L.degToRad(20))); // distance at which the ring frames the screen
    S.camera.position.set(0, L.lerp(-1.2, 0, out), L.lerp(fitD * .55, fitD, out) - close * fitD * .2);
    ring.position.y = L.lerp(-R * .95, 0, out) + close * .95; coin.position.y = ring.position.y;
    S.camera.lookAt(0, L.lerp(-R * .95, 0, out) * .55, 0);
    ring.scale.setScalar(L.lerp(1, .42, close));
    ring.rotation.z = t * .06 + p * 2.4;
    ring.rotation.x = L.lerp(.5, 0, out) + close * .25;
    tiles.forEach((m, i) => { m.rotation.x = i * .35 + t * .4 + p * 6; });
    coin.scale.setScalar(L.lerp(.001, 1, close)); coin.rotation.y = Math.sin(t * .8) * .35;
    // tell the page where the coin is on screen, so the section buttons can sit on the ring around it
    const w = S.host.clientWidth, h = S.host.clientHeight, c = coin.position.clone().project(S.camera), edge = new THREE.Vector3(R * ring.scale.x, coin.position.y, 0).project(S.camera);
    const st = S.host.parentElement.style; st.setProperty('--cx', (c.x + 1) / 2 * w + 'px'); st.setProperty('--cy', (1 - c.y) / 2 * h + 'px'); st.setProperty('--cr', Math.abs(edge.x - c.x) / 2 * w + 'px');
  };
}

/* ---------- loop ---------- */
const sizeAll = () => scenes.forEach(s => s.resize());
addEventListener('resize', sizeAll); sizeAll();
if (!reduce) (function loop() { const t = performance.now() / 1000; scenes.forEach(s => s.visible && s.draw(t)); requestAnimationFrame(loop); })();
else setTimeout(() => scenes.forEach(s => s.draw(0)), 50);
