import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const $ = (id) => document.getElementById(id);
const DEG = Math.PI / 180;
const Y_AXIS = new THREE.Vector3(0, 1, 0);
const X_AXIS = new THREE.Vector3(1, 0, 0);
const Z_AXIS = new THREE.Vector3(0, 0, 1);

const state = {
  ready: false,
  model: null,
  pivot: null,
  size: new THREE.Vector3(0, 0, 0),
  target: new THREE.Vector3(0, 0, 0),
  nodes: {},
  interior: [],
  fadeTargets: [],
  xray: false,
  xraySaved: new Map(),
  propRigs: [],
  propAngle: 0,
  propSpeed: 0,
  gimbalRigs: null,
  gimbalBase: null,
  explode: 0,
  explodeGroups: [],
  grouped: new Set(),
  baseDist: 0.8,
  baseTargetY: 0,
  explodeZoom: 1,
  currentView: '3q',
  tween: null,
  turntable: false,
  stats: { nodes: 0, meshes: 0, tris: 0, materials: 0 },
};

const canvas = $('c');
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
} catch (err) {
  showError('No se pudo crear WebGL: ' + (err && err.message ? err.message : String(err)));
  throw err;
}
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.setClearColor(0x000000, 0);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.01, 30);
camera.position.set(0.7, 0.45, -0.8);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.rotateSpeed = 0.7;
controls.zoomSpeed = 0.85;
controls.enablePan = true;
controls.minDistance = 0.35;
controls.maxDistance = 4.0;
controls.minPolarAngle = 0.0001;
controls.maxPolarAngle = Math.PI - 0.0001;
controls.autoRotateSpeed = 0.62;

// Entorno de estudio generado por Three.js, sin imagenes externas.
const pmrem = new THREE.PMREMGenerator(renderer);
const room = new RoomEnvironment();
scene.environment = pmrem.fromScene(room, 0.04).texture;
scene.environmentIntensity = 0.88;
room.dispose?.();

const hemi = new THREE.HemisphereLight(0x9fb2c8, 0x060708, 0.42);
scene.add(hemi);

const key = new THREE.DirectionalLight(0xfff3e4, 2.4);
key.position.set(1.5, 2.2, -1.7);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 0.1;
key.shadow.camera.far = 8;
key.shadow.bias = -0.00035;
key.shadow.normalBias = 0.006;
key.shadow.radius = 4;
const keyTarget = new THREE.Object3D();
keyTarget.position.set(0, 0.07, 0);
scene.add(keyTarget);
key.target = keyTarget;
scene.add(key);

const fill = new THREE.DirectionalLight(0xcfe2ff, 1.0);
fill.position.set(-1.6, 1.1, 1.0);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xffffff, 1.65);
rim.position.set(-0.2, 1.4, 2.4);
scene.add(rim);

// Relleno inferior para que la panza y el interior se lean sin ser una luz de estudio de suelo.
const under = new THREE.DirectionalLight(0xdce7f3, 0.75);
under.position.set(0.15, -1.8, -0.5);
scene.add(under);

let lastFrame = performance.now();
window.__M4_READY__ = false;

const VIEWS = {
  '3q': { dir: [0.54, 0.42, -0.73], dist: 0.98 },
  front: { dir: [0, 0.12, -1], dist: 0.98 },
  side: { dir: [1, 0.12, 0], dist: 0.98 },
  rear: { dir: [0, 0.12, 1], dist: 0.98 },
  top: { dir: [0, 1, 0.04], dist: 1.10 },
  bottom: { dir: [0, -1, -0.04], dist: 1.10 },
};

function showError(message) {
  const box = $('error');
  const loading = $('loading');
  if (loading) loading.classList.add('hidden');
  if (box) {
    box.hidden = false;
    box.textContent = message;
  }
  console.error(message);
}

function decodeBase64(b64) {
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}

function addExplodeGroup(re, offset) {
  const nodes = [];
  state.model.traverse((o) => {
    if (!o.name || state.grouped.has(o) || !re.test(o.name)) return;
    state.grouped.add(o);
    nodes.push({ node: o, base: o.position.clone() });
  });
  if (nodes.length) state.explodeGroups.push({ nodes, offset });
}

function setupModel(gltf) {
  const root = gltf.scene;
  root.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(root);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3());
  root.position.sub(new THREE.Vector3(center.x, box.min.y, center.z));
  root.updateMatrixWorld(true);

  const pivot = new THREE.Group();
  pivot.add(root);
  scene.add(pivot);

  state.model = root;
  state.pivot = pivot;
  state.size.copy(size);
  state.target.set(0, size.y * 0.48, 0);
  state.baseTargetY = state.target.y;
  state.explodeZoom = 1;
  state.baseDist = Math.max(size.x, size.y, size.z) * 1.55;
  controls.target.copy(state.target);
  controls.minDistance = state.baseDist * 0.4;
  controls.maxDistance = state.baseDist * 2.8;
  camera.near = 0.01;
  camera.far = 30;
  camera.updateProjectionMatrix();

  const materials = new Set();
  root.traverse((o) => {
    if (o.name) state.nodes[o.name] = o;
    state.stats.nodes++;
    if (!o.isMesh) return;
    state.stats.meshes++;
    const g = o.geometry;
    state.stats.tris += g.index ? g.index.count / 3 : (g.attributes.position ? g.attributes.position.count / 3 : 0);
    o.castShadow = true;
    o.receiveShadow = true;
    if (o.material) {
      (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => materials.add(m.uuid));
    }
    if (o.name.startsWith('INT_')) {
      o.visible = false;
      o.castShadow = false;
      o.receiveShadow = false;
      state.interior.push(o);
    }
  });
  state.stats.materials = materials.size;

  root.traverse((o) => {
    if (o.isMesh && !o.name.startsWith('INT_') && /^(Body_|Detail_|Logo_|Gimbal_|Motor_)/.test(o.name)) {
      state.fadeTargets.push(o);
    }
  });

  const propNames = ['Prop_FL', 'Prop_FR', 'Prop_RL', 'Prop_RR'];
  const signs = { Prop_FL: 1, Prop_FR: -1, Prop_RL: -1, Prop_RR: 1 };
  state.propRigs = propNames.map((name) => {
    const node = state.nodes[name];
    return node ? { node, base: node.quaternion.clone(), sign: signs[name] } : null;
  }).filter(Boolean);

  const yaw = state.nodes['Gimbal_Yaw_Axis'];
  const pitch = state.nodes['Gimbal_Pitch_Axis'];
  const roll = state.nodes['Gimbal_Roll_Axis'];
  if (yaw && pitch && roll) {
    state.gimbalRigs = { yaw, pitch, roll };
    state.gimbalBase = {
      yaw: yaw.quaternion.clone(),
      pitch: pitch.quaternion.clone(),
      roll: roll.quaternion.clone(),
    };
  }

  addExplodeGroup(/^(Body_TopCover|Body_TopRim|Body_TopSpine|Detail_BatterySeam|Logo_DJI|Detail_PowerButton|Detail_BatteryLED_)/, new THREE.Vector3(0, 0.12, 0));
  addExplodeGroup(/^Prop_(FL|FR|RL|RR)$/, new THREE.Vector3(0, 0.09, 0));
  addExplodeGroup(/^INT_Battery/, new THREE.Vector3(0, 0.10, 0.02));
  addExplodeGroup(/^Gimbal_Yaw_Axis$/, new THREE.Vector3(0, -0.02, -0.13));
  addExplodeGroup(/^(Body_BottomPlate|Detail_BottomVent_|Detail_BottomLatch_|Detail_ScrewBottom_)/, new THREE.Vector3(0, -0.08, 0));

  key.target.position.copy(state.target);
  key.target.updateMatrixWorld();
  const lightOffset = new THREE.Vector3(1.6, 2.4, -1.8);
  key.position.copy(state.target).add(lightOffset);
  const shadowExtent = Math.max(size.x, size.z) * 0.72;
  key.shadow.camera.left = -shadowExtent;
  key.shadow.camera.right = shadowExtent;
  key.shadow.camera.top = shadowExtent;
  key.shadow.camera.bottom = -shadowExtent;
  key.shadow.camera.updateProjectionMatrix();

  applyGimbal(0, 0, 0);
  applyExplode(0);
  setTurntable(false);
  setXray(false);
  state.ready = true;
  setView('3q', false);

  window.__M4_READY__ = true;
  $('loading').classList.add('hidden');
  document.documentElement.dataset.ready = 'true';
  console.log('[M4] listo', JSON.stringify(state.stats), 'vistas', state.baseDist.toFixed(3));
}

function viewPosition(name) {
  const v = VIEWS[name] || VIEWS['3q'];
  const dir = new THREE.Vector3(...v.dir).normalize();
  return state.target.clone().add(dir.multiplyScalar(state.baseDist * v.dist * state.explodeZoom));
}

function setView(name, animate = true) {
  if (!state.ready) return;
  if (!VIEWS[name]) name = '3q';
  state.currentView = name;
  setTurntable(false);
  const pos = viewPosition(name);
  controls.target.copy(state.target);
  camera.up.set(0, 1, 0);
  document.querySelectorAll('#views [data-view]').forEach((b) => {
    b.classList.toggle('active', b.dataset.view === name);
  });

  if (animate) {
    state.tween = {
      from: camera.position.clone(),
      to: pos,
      t0: performance.now(),
      dur: 620,
    };
    controls.enabled = false;
  } else {
    state.tween = null;
    camera.position.copy(pos);
    controls.enabled = true;
    controls.update();
  }
}

function cancelTween() {
  if (!state.tween) return;
  state.tween = null;
  controls.enabled = true;
  controls.update();
}

function applyExplode(value) {
  state.explode = Math.max(0, Math.min(100, Number(value) || 0));
  const t = state.explode / 100;
  for (const group of state.explodeGroups) {
    for (const item of group.nodes) {
      item.node.position.copy(item.base).addScaledVector(group.offset, t);
    }
  }

  // Al separar piezas el conjunto crece. Se amplia un poco el encuadre y se sube el objetivo.
  if (state.ready && state.tween) cancelTween();
  const prevZoom = state.explodeZoom || 1;
  const nextZoom = 1 + 0.28 * t;
  state.explodeZoom = nextZoom;
  state.target.y = state.baseTargetY + 0.045 * t;
  if (state.ready) {
    const dir = camera.position.clone().sub(controls.target);
    const oldDist = dir.length();
    if (oldDist > 1e-6) {
      dir.normalize();
      controls.target.copy(state.target);
      camera.position.copy(controls.target).addScaledVector(dir, oldDist * (nextZoom / prevZoom));
      controls.update();
    }
  }

  const out = $('explodev');
  if (out) out.textContent = `${Math.round(state.explode)}%`;
  const slider = $('explode');
  if (slider && Math.abs(Number(slider.value) - state.explode) > 0.5) slider.value = String(state.explode);
}

function applyGimbal(yawDeg, pitchDeg, rollDeg) {
  if (!state.gimbalRigs) return;
  const { yaw, pitch, roll } = state.gimbalRigs;
  yaw.quaternion.copy(state.gimbalBase.yaw).multiply(new THREE.Quaternion().setFromAxisAngle(Y_AXIS, yawDeg * DEG));
  pitch.quaternion.copy(state.gimbalBase.pitch).multiply(new THREE.Quaternion().setFromAxisAngle(X_AXIS, pitchDeg * DEG));
  roll.quaternion.copy(state.gimbalBase.roll).multiply(new THREE.Quaternion().setFromAxisAngle(Z_AXIS, rollDeg * DEG));
  const labels = [['yawv', yawDeg], ['pitchv', pitchDeg], ['rollv', rollDeg]];
  for (const [id, value] of labels) {
    const el = $(id);
    if (el) el.textContent = `${Math.round(value)}°`;
  }
  for (const [id, value] of [['yaw', yawDeg], ['pitch', pitchDeg], ['roll', rollDeg]]) {
    const el = $(id);
    if (el && Math.abs(Number(el.value) - value) > 0.01) el.value = String(value);
  }
}

function setPropSpeed(value) {
  state.propSpeed = Math.max(0, Math.min(100, Number(value) || 0)) / 100;
  const out = $('propv');
  if (out) out.textContent = `${Math.round(state.propSpeed * 100)}%`;
  const slider = $('propspin');
  if (slider && Math.abs(Number(slider.value) - state.propSpeed * 100) > 0.5) slider.value = String(Math.round(state.propSpeed * 100));
  if (state.propSpeed === 0) {
    state.propAngle = 0;
    for (const p of state.propRigs) p.node.quaternion.copy(p.base);
  }
}

function setTurntable(on) {
  state.turntable = !!on;
  controls.autoRotate = state.turntable;
  const btn = $('turntable');
  if (btn) {
    btn.classList.toggle('active', state.turntable);
    btn.setAttribute('aria-pressed', String(state.turntable));
  }
}

function fadeMesh(mesh, opacity) {
  if (state.xraySaved.has(mesh)) return;
  const original = mesh.material;
  const list = Array.isArray(original) ? original : [original];
  const clones = list.map((m) => {
    const c = m.clone();
    c.transparent = true;
    c.opacity = opacity;
    c.depthWrite = false;
    c.side = THREE.DoubleSide;
    c.needsUpdate = true;
    return c;
  });
  state.xraySaved.set(mesh, {
    original,
    castShadow: mesh.castShadow,
    receiveShadow: mesh.receiveShadow,
    renderOrder: mesh.renderOrder,
  });
  mesh.material = Array.isArray(original) ? clones : clones[0];
  mesh.castShadow = false;
  mesh.receiveShadow = false;
  mesh.renderOrder = 2;
}

function restoreXrayMaterials() {
  for (const [mesh, saved] of state.xraySaved.entries()) {
    mesh.material = saved.original;
    mesh.castShadow = saved.castShadow;
    mesh.receiveShadow = saved.receiveShadow;
    mesh.renderOrder = saved.renderOrder;
  }
  state.xraySaved.clear();
}

function setXray(on) {
  state.xray = !!on;
  if (state.xray) {
    for (const mesh of state.interior) mesh.visible = true;
    for (const mesh of state.fadeTargets) {
      const n = mesh.name;
      let opacity = 0.10;
      if (/^Gimbal_/.test(n)) opacity = 0.18;
      else if (/^Motor_/.test(n)) opacity = 0.22;
      fadeMesh(mesh, opacity);
    }
  } else {
    for (const mesh of state.interior) mesh.visible = false;
    restoreXrayMaterials();
  }
  const btn = $('xray');
  if (btn) {
    btn.classList.toggle('active', state.xray);
    btn.setAttribute('aria-pressed', String(state.xray));
  }
}

function resetAll() {
  setXray(false);
  setExplode(0);
  setPropSpeed(0);
  applyGimbal(0, 0, 0);
  setTurntable(false);
  setView('3q', true);
}

function setExplode(value) {
  applyExplode(value);
}

function bindUI() {
  $('views')?.addEventListener('click', (event) => {
    const btn = event.target.closest('button[data-view]');
    if (!btn) return;
    setView(btn.dataset.view, true);
  });
  $('xray')?.addEventListener('click', () => setXray(!state.xray));
  $('turntable')?.addEventListener('click', () => {
    cancelTween();
    setTurntable(!state.turntable);
  });
  $('explode')?.addEventListener('input', (event) => applyExplode(event.target.value));
  $('propspin')?.addEventListener('input', (event) => setPropSpeed(event.target.value));
  for (const id of ['yaw', 'pitch', 'roll']) {
    $(id)?.addEventListener('input', () => {
      applyGimbal(Number($('yaw').value), Number($('pitch').value), Number($('roll').value));
    });
  }
  $('reset')?.addEventListener('click', resetAll);
  canvas.addEventListener('pointerdown', cancelTween);
  canvas.addEventListener('wheel', cancelTween, { passive: true });
  window.addEventListener('resize', () => {
    renderer.setSize(window.innerWidth, window.innerHeight);
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
  });
}

function animate() {
  requestAnimationFrame(animate);
  const now = performance.now();
  const dt = Math.min((now - lastFrame) / 1000, 0.05);
  lastFrame = now;

  if (state.tween) {
    const tw = state.tween;
    const k = Math.min(1, (performance.now() - tw.t0) / tw.dur);
    const e = 1 - Math.pow(1 - k, 3);
    camera.position.lerpVectors(tw.from, tw.to, e);
    camera.lookAt(controls.target);
    if (k >= 1) {
      state.tween = null;
      controls.enabled = true;
      controls.update();
    }
  } else {
    controls.update();
  }

  if (state.propSpeed > 0) {
    state.propAngle += dt * 46 * state.propSpeed;
    for (const p of state.propRigs) {
      p.node.quaternion.copy(p.base).multiply(new THREE.Quaternion().setFromAxisAngle(Y_AXIS, p.sign * state.propAngle));
    }
  }

  renderer.render(scene, camera);
}

function loadModel() {
  const b64 = window.__M4_GLB_B64__;
  if (!b64 || b64.startsWith('/*__')) {
    showError('No se encontro el modelo incrustado. Vuelve a construir el visor.');
    return;
  }
  let buffer;
  try {
    buffer = decodeBase64(b64);
  } catch (err) {
    showError('Base64 invalido: ' + String(err));
    return;
  }
  const loader = new GLTFLoader();
  loader.parse(buffer, '', (gltf) => {
    try {
      setupModel(gltf);
    } catch (err) {
      showError('Error preparando el modelo: ' + (err && err.stack ? err.stack : String(err)));
    }
  }, (err) => {
    showError('Error cargando el GLB: ' + (err && err.message ? err.message : String(err)));
  });
}

bindUI();
loadModel();
animate();

window.__M4__ = {
  get ready() { return state.ready; },
  get stats() { return { ...state.stats, interior: state.interior.length, fade: state.fadeTargets.length, explodeGroups: state.explodeGroups.length }; },
  setView: (name, animate = true) => setView(name, animate),
  setXray,
  setExplode,
  setGimbal: (gimbal) => applyGimbal(Number(gimbal.yaw || 0), Number(gimbal.pitch || 0), Number(gimbal.roll || 0)),
  setPropSpeed,
  setTurntable,
  reset: resetAll,
  getState: () => ({
    xray: state.xray,
    explode: state.explode,
    propSpeed: state.propSpeed,
    turntable: state.turntable,
    view: state.currentView,
    gimbal: {
      yaw: Number($('yaw')?.value || 0),
      pitch: Number($('pitch')?.value || 0),
      roll: Number($('roll')?.value || 0),
    },
    camera: {
      position: camera.position.toArray().map((v) => Number(v.toFixed(3))),
      target: controls.target.toArray().map((v) => Number(v.toFixed(3))),
      distance: Number(camera.position.distanceTo(controls.target).toFixed(3)),
    },
  }),
};
