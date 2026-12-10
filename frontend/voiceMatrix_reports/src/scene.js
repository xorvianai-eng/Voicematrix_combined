import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const DURATION = 12;
const SEED = 9032026;
const INK = new THREE.Color(0x090d0c);
const GOLD = new THREE.Color(0xe6bd58);
const PALE = new THREE.Color(0xf2dfa0);

function mulberry32(seed) {
  return function rand() {
    seed |= 0; seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function makeLabel(title, value, color = '#e6bd58', compact = false) {
  const canvas = document.createElement('canvas');
  canvas.width = 512; canvas.height = 144;
  const context = canvas.getContext('2d');
  context.clearRect(0, 0, 512, 144);
  context.textAlign = 'center';
  context.fillStyle = 'rgba(9,13,12,.76)';
  context.beginPath(); context.roundRect(34, 15, 444, 112, 16); context.fill();
  context.strokeStyle = 'rgba(230,189,88,.2)'; context.lineWidth = 2; context.stroke();
  context.fillStyle = '#f0ecdf';
  context.font = `500 ${compact ? 27 : 31}px Manrope, sans-serif`;
  context.fillText(title, 256, 60, 420);
  context.fillStyle = color;
  context.font = '600 30px Manrope, sans-serif';
  context.fillText(value, 256, 104, 420);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.minFilter = THREE.LinearFilter;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, transparent: true, depthWrite: false, depthTest: true }));
  sprite.scale.set(2.65, 0.745, 1);
  sprite.renderOrder = 5;
  return sprite;
}

function sourceDisplayValue(item) {
  return item.displayValue || `${item.score}%`;
}

function createBarMaterial(color, shared) {
  return new THREE.ShaderMaterial({
    uniforms: { uColor: { value: new THREE.Color(color) }, uPhase: shared.uPhase, uSelected: { value: 0 } },
    vertexShader: `
      varying float vY; varying vec3 vNormal; varying vec3 vView;
      void main(){
        vY=position.y; vec4 mv=modelViewMatrix*vec4(position,1.0);
        vNormal=normalize(normalMatrix*normal); vView=normalize(-mv.xyz);
        gl_Position=projectionMatrix*mv;
      }`,
    fragmentShader: `
      uniform vec3 uColor; uniform float uPhase; uniform float uSelected;
      varying float vY; varying vec3 vNormal; varying vec3 vView;
      void main(){
        float facing=abs(dot(normalize(vNormal),normalize(vView)));
        float rim=pow(1.0-facing,2.0);
        float sweep=pow(max(0.0,sin(vY*8.0-uPhase*2.0)),14.0)*0.16;
        float light=0.30+vY*0.72;
        vec3 color=uColor*(light+rim*0.55+sweep+uSelected*0.18);
        color+=vec3(0.12,0.105,0.065)*pow(vY,8.0);
        gl_FragColor=vec4(color,1.0);
      }`
  });
}

function createDonutSegment(start, end, color) {
  const outer = 2.65, inner = 1.63;
  const shape = new THREE.Shape();
  shape.moveTo(Math.cos(start) * outer, Math.sin(start) * outer);
  shape.absarc(0, 0, outer, start, end, false);
  shape.lineTo(Math.cos(end) * inner, Math.sin(end) * inner);
  shape.absarc(0, 0, inner, end, start, true);
  shape.closePath();
  const geometry = new THREE.ExtrudeGeometry(shape, { depth: 0.34, bevelEnabled: true, bevelSegments: 2, steps: 1, bevelSize: 0.035, bevelThickness: 0.035, curveSegments: 48 });
  geometry.translate(0, 0, -0.17);
  const material = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.09, metalness: 0.12, roughness: 0.32 });
  return new THREE.Mesh(geometry, material);
}

export function initReportScene({ report, onSelect }) {
  const { nakshatras: NAKSHATRAS, categories: CATEGORIES, statuses: STATUSES, statusColors: STATUS_COLORS, meta } = report;
  const mount = document.getElementById('scene-mount');
  const stage = document.getElementById('visual-stage');
  const tooltip = document.getElementById('scene-tooltip');
  const rand = mulberry32(SEED);
  const lowPower = matchMedia('(max-width: 680px)').matches || (navigator.hardwareConcurrency || 8) <= 4;
  const renderer = new THREE.WebGLRenderer({ antialias: !lowPower, alpha: true, preserveDrawingBuffer: false, powerPreference: lowPower ? 'low-power' : 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, lowPower ? 1.25 : 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.setClearColor(INK, 0);
  renderer.domElement.setAttribute('aria-hidden', 'true');
  mount.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(INK, 25, 58);
  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 100);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.065;
  controls.enablePan = true;
  controls.screenSpacePanning = true;
  controls.panSpeed = 0.65;
  controls.rotateSpeed = 0.55;
  controls.zoomSpeed = 0.75;
  controls.minDistance = 10;
  controls.maxDistance = 30;
  controls.minPolarAngle = 0.4;
  controls.maxPolarAngle = 1.48;
  controls.autoRotateSpeed = 0.42;
  controls.target.set(0, 2.05, 0);

  const world = new THREE.Group();
  scene.add(world);
  scene.add(new THREE.HemisphereLight(0xf4dfaa, 0x13221e, 1.5));
  const key = new THREE.DirectionalLight(0xffdda0, 2.1); key.position.set(6, 10, 8); scene.add(key);
  const fill = new THREE.DirectionalLight(0x82b9d0, 0.85); fill.position.set(-7, 4, -5); scene.add(fill);

  const shared = { uPhase: { value: 0 } };
  const ground = new THREE.Group();
  world.add(ground);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(6.75, 96), new THREE.MeshBasicMaterial({ color: 0x0c1210, transparent: true, opacity: 0.9, depthWrite: false }));
  disc.rotation.x = -Math.PI / 2; disc.position.y = -0.055; ground.add(disc);
  [2.0, 3.5, 5.0, 6.6].forEach((radius, index) => {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(radius, index === 3 ? 0.014 : 0.007, 4, 144), new THREE.MeshBasicMaterial({ color: index === 3 ? GOLD : PALE, transparent: true, opacity: index === 3 ? 0.3 : 0.12, blending: THREE.AdditiveBlending, depthWrite: false }));
    ring.rotation.x = Math.PI / 2; ground.add(ring);
  });
  const gridPositions = [];
  for (let i = 0; i < 24; i++) {
    const angle = i / 24 * Math.PI * 2;
    gridPositions.push(Math.cos(angle) * 1.1, 0, Math.sin(angle) * 1.1, Math.cos(angle) * 6.6, 0, Math.sin(angle) * 6.6);
  }
  const gridGeometry = new THREE.BufferGeometry(); gridGeometry.setAttribute('position', new THREE.Float32BufferAttribute(gridPositions, 3));
  ground.add(new THREE.LineSegments(gridGeometry, new THREE.LineBasicMaterial({ color: GOLD, transparent: true, opacity: 0.07 })));

  const axisPositions = [];
  for (let i = 0; i <= 5; i++) {
    const y = i * 0.85;
    axisPositions.push(-5.9, y, 0, -5.65, y, 0);
  }
  const axisGeometry = new THREE.BufferGeometry(); axisGeometry.setAttribute('position', new THREE.Float32BufferAttribute(axisPositions, 3));
  ground.add(new THREE.LineSegments(axisGeometry, new THREE.LineBasicMaterial({ color: PALE, transparent: true, opacity: 0.24 })));

  const barGeometry = new RoundedBoxGeometry(0.55, 1, 0.55, 3, 0.055);
  barGeometry.translate(0, 0.5, 0);
  const edgeGeometry = new THREE.EdgesGeometry(barGeometry, 24);
  const nakshatraGroup = new THREE.Group();
  const categoryGroup = new THREE.Group();
  const statusGroup = new THREE.Group();
  world.add(nakshatraGroup, categoryGroup, statusGroup);
  const pickables = { nakshatras: [], categories: [], status: [] };
  const categoryNodes = [];
  const hubNodes = [];

  function addBar(item, index, count, kind, group) {
    const isNakshatra = kind === 'nakshatras';
    const color = isNakshatra ? STATUS_COLORS[item.status] : item.color;
    const height = 0.65 + item.score / 100 * 4.0;
    const mesh = new THREE.Mesh(barGeometry, createBarMaterial(color, shared));
    if (isNakshatra || count > 7) {
      const angle = index / count * Math.PI * 2 + Math.PI / 12;
      const radiusX = isNakshatra ? 4.65 : 4.1;
      const radiusZ = isNakshatra ? 3.25 : 2.8;
      mesh.position.set(Math.cos(angle) * radiusX, 0, Math.sin(angle) * radiusZ);
      mesh.rotation.y = -angle;
    } else {
      const spacing = Math.min(2.05, 10.5 / Math.max(1, count - 1));
      mesh.position.set((index - (count - 1) / 2) * spacing, 0, 0);
    }
    mesh.scale.y = height;
    mesh.userData = { kind: isNakshatra ? 'nakshatra' : 'category', item, baseHeight: height, index, selectionTarget: 0 };
    const edges = new THREE.LineSegments(edgeGeometry, new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.25 }));
    mesh.add(edges);
    group.add(mesh);
    const shortName = item.name.replace('Uttara Bhadrapada', 'U. Bhadrapada').replace('Uttara Phalguni', 'U. Phalguni');
    const label = makeLabel(shortName, sourceDisplayValue(item), color, shortName.length > 15);
    label.position.copy(mesh.position); label.position.y = height + 0.52;
    label.userData.bar = mesh;
    group.add(label);
    pickables[kind].push(mesh);

    if (!isNakshatra) {
      const node = new THREE.Mesh(new THREE.OctahedronGeometry(0.15, 0), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.9 }));
      node.position.set(mesh.position.x, height + 0.08, mesh.position.z);
      node.userData.baseY = node.position.y;
      group.add(node); categoryNodes.push(node);
      const nodeRing = new THREE.Mesh(new THREE.TorusGeometry(0.72, 0.012, 5, 64), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.28, blending: THREE.AdditiveBlending, depthWrite: false }));
      nodeRing.rotation.x = Math.PI / 2; nodeRing.position.set(mesh.position.x, 0.035, mesh.position.z); group.add(nodeRing);
    }
    return mesh;
  }
  NAKSHATRAS.forEach((item, index) => addBar(item, index, NAKSHATRAS.length, 'nakshatras', nakshatraGroup));
  CATEGORIES.forEach((item, index) => addBar(item, index, CATEGORIES.length, 'categories', categoryGroup));

  const topNodeGeometry = new THREE.SphereGeometry(0.085, 8, 6);
  const topNodeMaterial = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.8 });
  const topNodes = new THREE.InstancedMesh(topNodeGeometry, topNodeMaterial, NAKSHATRAS.length);
  const topDummy = new THREE.Object3D();
  pickables.nakshatras.forEach((bar, index) => {
    topDummy.position.set(bar.position.x, bar.userData.baseHeight + 0.08, bar.position.z);
    topDummy.updateMatrix(); topNodes.setMatrixAt(index, topDummy.matrix);
    topNodes.setColorAt(index, new THREE.Color(STATUS_COLORS[bar.userData.item.status]));
  });
  topNodes.instanceMatrix.needsUpdate = true;
  if (topNodes.instanceColor) topNodes.instanceColor.needsUpdate = true;
  nakshatraGroup.add(topNodes);

  const connectionPositions = [];
  const connectionColors = [];
  const hubPositions = CATEGORIES.map((category, index) => {
    const angle = index / CATEGORIES.length * Math.PI * 2 + 0.4;
    const position = new THREE.Vector3(Math.cos(angle) * 1.75, 0.28, Math.sin(angle) * 1.25);
    const hub = new THREE.Mesh(new THREE.OctahedronGeometry(0.17, 0), new THREE.MeshBasicMaterial({ color: category.color, transparent: true, opacity: 0.82 }));
    hub.position.copy(position); hub.userData.phase = index * 0.7;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.01, 4, 40), new THREE.MeshBasicMaterial({ color: category.color, transparent: true, opacity: 0.3, depthWrite: false }));
    ring.rotation.x = Math.PI / 2; ring.position.set(position.x, 0.035, position.z); hub.add(ring);
    nakshatraGroup.add(hub); hubNodes.push(hub);
    return position;
  });
  pickables.nakshatras.forEach((bar) => {
    const categoryName = bar.userData.item.category === 'Healer' ? 'Communicator' : bar.userData.item.category;
    const categoryIndex = CATEGORIES.findIndex((category) => category.short === categoryName);
    // Ungrouped signals and reports without groups remain valid; do not connect
    // them to an unrelated fallback hub.
    if (categoryIndex < 0 || !hubPositions[categoryIndex]) return;
    const hub = hubPositions[categoryIndex];
    connectionPositions.push(bar.position.x, 0.09, bar.position.z, hub.x, hub.y, hub.z);
    const color = new THREE.Color(CATEGORIES[categoryIndex].color);
    connectionColors.push(color.r, color.g, color.b, color.r, color.g, color.b);
  });
  const connectionGeometry = new THREE.BufferGeometry();
  connectionGeometry.setAttribute('position', new THREE.Float32BufferAttribute(connectionPositions, 3));
  connectionGeometry.setAttribute('color', new THREE.Float32BufferAttribute(connectionColors, 3));
  const connections = new THREE.LineSegments(connectionGeometry, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.28, blending: THREE.AdditiveBlending, depthWrite: false }));
  nakshatraGroup.add(connections);

  const selectionRing = new THREE.Mesh(new THREE.TorusGeometry(0.53, 0.025, 6, 64), new THREE.MeshBasicMaterial({ color: PALE, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
  selectionRing.rotation.x = Math.PI / 2; selectionRing.position.y = 0.025; world.add(selectionRing);
  const selectionTarget = new THREE.Vector3();

  statusGroup.position.y = 3.1;
  statusGroup.rotation.set(-0.28, 0.28, 0);
  let arc = -Math.PI / 2;
  STATUSES.forEach((status) => {
    if (status.count === 0) return;
    const sweep = status.count / meta.mapped * Math.PI * 2;
    const gap = Math.min(0.045, sweep * 0.18);
    const mesh = createDonutSegment(arc + gap, arc + sweep - gap, STATUS_COLORS[status.key]);
    mesh.userData = { kind: 'status', item: status, index: pickables.status.length };
    statusGroup.add(mesh); pickables.status.push(mesh);
    const mid = arc + sweep / 2;
    const label = makeLabel(status.name, `${status.count} / ${meta.mapped}`, STATUS_COLORS[status.key]);
    label.position.set(Math.cos(mid) * 3.75, Math.sin(mid) * 3.75, 0.15);
    label.scale.set(2.15, 0.605, 1);
    statusGroup.add(label);
    arc += sweep;
  });
  const centerLabel = makeLabel('Status map', `${meta.mapped} signals`, '#f2dfa0');
  centerLabel.position.set(0, 0, 0.5); centerLabel.scale.set(2.35, 0.66, 1); statusGroup.add(centerLabel);
  const halo = new THREE.Mesh(new THREE.TorusGeometry(3.08, 0.012, 5, 160), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: 0.22, blending: THREE.AdditiveBlending, depthWrite: false }));
  halo.position.z = -0.32; statusGroup.add(halo);

  const orbit = new THREE.Group();
  const orbitRing = new THREE.Mesh(new THREE.TorusGeometry(7.2, 0.009, 4, 180), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: 0.11, blending: THREE.AdditiveBlending, depthWrite: false }));
  orbitRing.rotation.set(1.13, 0.12, -0.18); orbit.add(orbitRing); world.add(orbit);
  const nodeGeometry = new THREE.SphereGeometry(0.035, 6, 4);
  const nodes = new THREE.InstancedMesh(nodeGeometry, new THREE.MeshBasicMaterial({ color: PALE, transparent: true, opacity: 0.55 }), 28);
  const dummy = new THREE.Object3D();
  for (let i = 0; i < 28; i++) {
    const a = i / 28 * Math.PI * 2;
    dummy.position.set(Math.cos(a) * 7.2, Math.sin(a) * 7.2, 0);
    dummy.scale.setScalar(0.7 + rand() * 0.8); dummy.updateMatrix(); nodes.setMatrixAt(i, dummy.matrix);
  }
  orbitRing.add(nodes);

  const DUST_COUNT = lowPower ? 140 : 240;
  const dustPositions = new Float32Array(DUST_COUNT * 3);
  for (let i = 0; i < DUST_COUNT; i++) {
    const angle = rand() * Math.PI * 2;
    const radius = 5 + rand() * 9;
    dustPositions[i * 3] = Math.cos(angle) * radius;
    dustPositions[i * 3 + 1] = (rand() - 0.35) * 11;
    dustPositions[i * 3 + 2] = Math.sin(angle) * radius - 3;
  }
  const dustGeometry = new THREE.BufferGeometry(); dustGeometry.setAttribute('position', new THREE.BufferAttribute(dustPositions, 3));
  const dust = new THREE.Points(dustGeometry, new THREE.PointsMaterial({ color: GOLD, size: 0.025, transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, depthWrite: false }));
  scene.add(dust);

  let mode = 'nakshatras';
  let selected = { kind: 'nakshatra', item: NAKSHATRAS.reduce((a, b) => a.score >= b.score ? a : b) };
  let paused = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let deterministic = false;
  let userInteracted = false;
  let simT = 0, accumulator = 0, modeBlend = 1;
  let pointerStart = null;
  const desiredTarget = new THREE.Vector3(0, 2.05, 0);
  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  const clock = new THREE.Clock();
  const STEP = 1 / 60;
  let frames = 0, frameEma = 16.7, lastStatsTime = performance.now();

  function updateSelection(snap = false) {
    [...pickables.nakshatras, ...pickables.categories].forEach((bar) => {
      const active = selected.kind === bar.userData.kind && selected.item.name === bar.userData.item.name;
      bar.userData.selectionTarget = active ? 1 : 0;
      if (snap) bar.material.uniforms.uSelected.value = bar.userData.selectionTarget;
      if (active && ((mode === 'nakshatras' && bar.userData.kind === 'nakshatra') || (mode === 'categories' && bar.userData.kind === 'category'))) {
        selectionRing.visible = true;
        selectionTarget.set(bar.position.x, 0.025, bar.position.z);
        if (snap) selectionRing.position.copy(selectionTarget);
      }
    });
    pickables.status.forEach((segment) => {
      const active = selected.kind === 'status' && selected.item.key === segment.userData.item.key;
      segment.scale.setScalar(active ? 1.045 : 1);
      segment.material.emissiveIntensity = active ? 0.28 : 0.09;
    });
    if (mode === 'status') selectionRing.visible = false;
  }

  function setMode(nextMode) {
    if (!pickables[nextMode] || ((nextMode === 'nakshatras' || nextMode === 'categories') && !pickables[nextMode].length)) return;
    mode = nextMode;
    nakshatraGroup.visible = mode === 'nakshatras';
    categoryGroup.visible = mode === 'categories';
    statusGroup.visible = mode === 'status';
    desiredTarget.set(0, mode === 'status' ? 2.8 : 2.05, 0);
    modeBlend = paused || deterministic ? 1 : 0;
    if (mode === 'nakshatras') selected = { kind: 'nakshatra', item: NAKSHATRAS.reduce((a, b) => a.score >= b.score ? a : b) };
    if (mode === 'categories') selected = { kind: 'category', item: CATEGORIES[0] };
    if (mode === 'status') {
      const item = report.schemaVersion === 2 ? (STATUSES.find((status) => status.count > 0) || STATUSES[0]) : (STATUSES[1] || STATUSES[0]);
      selected = { kind: 'status', item };
    }
    tooltip.style.display = 'none';
    updateSelection(paused || deterministic); sample(simT, deterministic); draw();
    window.__SCENE_STATS__ = sceneStats();
  }

  function setCameraHome() {
    const compact = camera.aspect < 1;
    const distance = compact ? 19.2 : 15.8;
    camera.position.set(distance * 0.46, distance * 0.43 + 1.1, distance);
    controls.target.copy(desiredTarget);
    camera.lookAt(controls.target);
    controls.update();
  }

  function sample(t, deterministicCamera = false, snap = false) {
    const loopT = ((t % DURATION) + DURATION) % DURATION;
    const phase = loopT / DURATION * Math.PI * 2;
    shared.uPhase.value = phase;
    world.rotation.y = Math.sin(phase) * 0.035;
    world.rotation.x = Math.cos(phase) * 0.005;
    world.scale.setScalar(camera.aspect < 1 ? 0.86 : 1);
    const transition = 1 - Math.pow(1 - modeBlend, 3);
    [nakshatraGroup, categoryGroup, statusGroup].forEach((group) => {
      group.scale.setScalar(0.92 + transition * 0.08);
      group.position.y = (group === statusGroup ? 3.1 : 0) - (1 - transition) * 0.22;
    });
    if (deterministicCamera) {
      const compact = camera.aspect < 1;
      const distance = compact ? 19.2 : 15.8;
      const orbital = Math.sin(phase) * 0.018;
      camera.position.set(distance * (0.46 + orbital), distance * 0.43 + 1.1, distance);
      controls.target.copy(desiredTarget);
      camera.lookAt(controls.target);
    } else {
      controls.target.lerp(desiredTarget, snap ? 1 : 0.08);
    }
    [...pickables.nakshatras, ...pickables.categories].forEach((bar) => {
      const uniform = bar.material.uniforms.uSelected;
      uniform.value = snap ? bar.userData.selectionTarget : THREE.MathUtils.lerp(uniform.value, bar.userData.selectionTarget, 0.14);
    });
    selectionRing.position.lerp(selectionTarget, snap ? 1 : 0.18);
    selectionRing.scale.setScalar(1 + Math.sin(phase * 2) * 0.055);
    selectionRing.material.opacity = 0.7 + Math.sin(phase * 2) * 0.18;
    orbit.rotation.y = Math.sin(phase) * 0.08;
    orbit.rotation.z = Math.cos(phase) * 0.018;
    statusGroup.rotation.z = Math.sin(phase) * 0.025;
    halo.material.opacity = 0.17 + (Math.sin(phase * 2) * 0.5 + 0.5) * 0.12;
    dust.rotation.y = Math.sin(phase) * 0.035;
    topNodeMaterial.opacity = 0.68 + (Math.sin(phase * 2) * 0.5 + 0.5) * 0.25;
    categoryNodes.forEach((node, index) => {
      node.rotation.x = phase + index * 0.35;
      node.rotation.y = phase * 2 + index * 0.5;
      node.position.y = node.userData.baseY + Math.sin(phase + index * 0.7) * 0.07;
    });
    hubNodes.forEach((hub) => {
      hub.rotation.y = phase + hub.userData.phase;
      hub.scale.setScalar(0.92 + (Math.sin(phase * 2 + hub.userData.phase) * 0.5 + 0.5) * 0.18);
    });
  }
  function draw() { renderer.render(scene, camera); }
  function resize() {
    const width = Math.max(1, mount.clientWidth), height = Math.max(1, mount.clientHeight);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.fov = camera.aspect < 1 ? 42 : 38;
    camera.updateProjectionMatrix();
    if (!userInteracted || deterministic) setCameraHome();
    sample(simT, deterministic, true); draw();
  }
  function sceneStats() {
    return { fps: 0, drawCalls: renderer.info.render.calls, triangles: renderer.info.render.triangles, dataBars: NAKSHATRAS.length + CATEGORIES.length, particles: DUST_COUNT, connections: connectionPositions.length / 6, categoryNodes: CATEGORIES.length, mode, pixelRatio: renderer.getPixelRatio(), controls: 'orbit-rotate-pan-zoom', lowPower };
  }
  function refreshStats(now) {
    frames++;
    if (now - lastStatsTime > 1000) {
      window.__SCENE_STATS__ = { ...sceneStats(), fps: Math.round(frames * 1000 / (now - lastStatsTime)) };
      frames = 0; lastStatsTime = now;
    }
  }
  function getHit(event) {
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.set((event.clientX - rect.left) / rect.width * 2 - 1, -(event.clientY - rect.top) / rect.height * 2 + 1);
    raycaster.setFromCamera(pointer, camera);
    return raycaster.intersectObjects(pickables[mode], false)[0]?.object || null;
  }
  function showTooltip(event, hit) {
    if (!hit) { tooltip.style.display = 'none'; return; }
    const { kind, item } = hit.userData;
    tooltip.textContent = kind === 'status' ? `${item.name} · ${item.count} / ${meta.mapped}` : `${item.name} · ${sourceDisplayValue(item)}`;
    const rect = stage.getBoundingClientRect();
    tooltip.style.left = `${Math.max(8, Math.min(rect.width - 165, event.clientX - rect.left + 12))}px`;
    tooltip.style.top = `${Math.max(8, event.clientY - rect.top - 36)}px`;
    tooltip.style.display = 'block';
  }

  controls.addEventListener('start', () => { userInteracted = true; tooltip.style.display = 'none'; });
  controls.addEventListener('change', () => { if (paused) draw(); });
  renderer.domElement.addEventListener('pointerdown', (event) => {
    pointerStart = { x: event.clientX, y: event.clientY, button: event.button };
    tooltip.style.display = 'none';
  });
  renderer.domElement.addEventListener('pointermove', (event) => {
    if (!pointerStart && event.pointerType !== 'touch') {
      const hovered = getHit(event);
      renderer.domElement.style.cursor = hovered ? 'pointer' : 'grab';
      showTooltip(event, hovered);
    }
  });
  renderer.domElement.addEventListener('pointerup', (event) => {
    if (!pointerStart) return;
    const distance = Math.hypot(event.clientX - pointerStart.x, event.clientY - pointerStart.y);
    const wasPrimary = pointerStart.button === 0;
    pointerStart = null;
    if (distance < 6 && wasPrimary) {
      const hit = getHit(event);
      if (hit) {
        selected = { kind: hit.userData.kind, item: hit.userData.item };
        updateSelection(paused); onSelect(selected); draw();
      }
    }
  });
  renderer.domElement.addEventListener('pointercancel', () => { pointerStart = null; });
  renderer.domElement.addEventListener('pointerleave', () => { if (!pointerStart) tooltip.style.display = 'none'; });
  renderer.domElement.addEventListener('contextmenu', (event) => event.preventDefault());

  renderer.setAnimationLoop(() => {
    const now = performance.now();
    const dt = Math.min(clock.getDelta(), 0.1);
    if (document.hidden) return;
    if (paused) { controls.update(dt); return; }
    frameEma = frameEma * 0.96 + dt * 1000 * 0.04;
    if (frameEma > 30 && renderer.getPixelRatio() > 1 && now > 6000) {
      renderer.setPixelRatio(1); resize(); frameEma = 16.7;
    }
    accumulator += dt;
    while (accumulator >= STEP) { accumulator -= STEP; simT += STEP; }
    modeBlend = Math.min(1, modeBlend + dt * 2.8);
    controls.autoRotate = !deterministic;
    controls.update(dt);
    sample(simT, deterministic); draw(); refreshStats(now);
  });

  window.__seek = (time) => {
    const value = Number(time);
    paused = true; deterministic = true; accumulator = 0; modeBlend = 1;
    controls.autoRotate = false; controls.enableDamping = false;
    simT = Number.isFinite(value) && value >= 0 ? value : 0;
    updateSelection(true); sample(simT, true, true); draw();
  };
  window.__play = () => { paused = false; deterministic = false; accumulator = 0; controls.enableDamping = true; controls.autoRotate = true; clock.getDelta(); };
  window.__setPaused = (value) => {
    paused = Boolean(value); accumulator = 0; controls.autoRotate = !paused && !deterministic; clock.getDelta();
    sample(simT, deterministic, true); draw();
  };
  window.__isScenePaused = () => paused;
  window.__CAMERA_STATE__ = () => ({
    position: camera.position.toArray(), target: controls.target.toArray(), distance: camera.position.distanceTo(controls.target),
    autoRotate: controls.autoRotate, panEnabled: controls.enablePan, zoomEnabled: controls.enableZoom, rotateEnabled: controls.enableRotate, mode
  });
  document.addEventListener('visibilitychange', () => clock.getDelta());
  renderer.debug.onShaderError = () => {
    renderer.domElement.style.display = 'none';
    document.body.classList.remove('webgl-ready');
    document.body.classList.add('scene-unavailable');
    document.getElementById('stage-loading').textContent = '3D view unavailable · All report values remain accessible below';
  };

  const observer = new ResizeObserver(resize);
  observer.observe(mount);
  resize(); setMode('nakshatras');
  document.body.classList.add('webgl-ready');
  const timeParam = new URLSearchParams(location.search).get('t');
  if (timeParam !== null) window.__seek(timeParam);
  else { controls.autoRotate = !paused; setCameraHome(); }
  window.__SCENE_STATS__ = sceneStats();
  window.__SCENE_READY__ = true;

  return {
    setMode,
    setPaused(value) { window.__setPaused(value); },
    resetView() { userInteracted = false; setCameraHome(); sample(simT, deterministic, true); draw(); },
    selectNakshatra(name) {
      const item = NAKSHATRAS.find((entry) => entry.name === name);
      if (!item) return;
      selected = { kind: 'nakshatra', item }; updateSelection(paused || deterministic); sample(simT, deterministic); draw();
    },
    selectCategory(short) {
      const item = CATEGORIES.find((entry) => entry.short === short);
      if (!item) return;
      selected = { kind: 'category', item }; updateSelection(paused || deterministic); sample(simT, deterministic); draw();
    }
  };
}
