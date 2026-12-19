"use client";

// The space scene: stars, far nebulae, and Ember in the middle.
//
// Ember is its DNA nebula face (rendered by the backend) inside a cloud of
// particles. What it is doing changes how the cloud moves:
//   thinking       fast swirl, brighter        learning   particles stream inward
//   consolidating  slow dreaming waves         pruning    some particles drift away and fade
//   sleeping       dim, slow breathing         practising small quick sparks
// Around it: the sleep-pressure ring (Process S, with the two thresholds that
// the inner clock moves) and a small sun/moon orbiting once per Ember day
// (Process C). The heartbeat makes the whole thing pulse. Once time speeds up
// after 33, the starfield turns faster too.

import { useEffect, useRef } from "react";
import * as THREE from "three";
import type { EmberState, MoodKey, Status } from "@/lib/types";

const MOOD_HUE_SHIFT: Record<MoodKey, { h: number; s: number; l: number }> = {
  happy: { h: 0.12, s: 0.85, l: 0.62 },
  curious: { h: 0.52, s: 0.8, l: 0.6 },
  calm: { h: -1, s: 0.6, l: 0.58 },
  tired: { h: -1, s: 0.3, l: 0.45 },
  stressed: { h: 0.02, s: 0.9, l: 0.55 },
  sad: { h: 0.63, s: 0.55, l: 0.45 },
  asleep: { h: 0.66, s: 0.5, l: 0.35 },
};

interface Look {
  speed: number;
  contract: number;
  scatter: number;
  wave: number;
  bright: number;
  face: number;
  spark: number;
}

const LOOKS: Record<Status, Look> = {
  awake: { speed: 0.25, contract: 0, scatter: 0, wave: 0.1, bright: 0.85, face: 1, spark: 0 },
  practising: { speed: 0.45, contract: 0, scatter: 0, wave: 0.1, bright: 0.95, face: 1, spark: 1 },
  thinking: { speed: 1.5, contract: 0.2, scatter: 0, wave: 0, bright: 1.3, face: 1.1, spark: 0.3 },
  learning: { speed: 0.9, contract: 1, scatter: 0, wave: 0.2, bright: 1.35, face: 1.05, spark: 0 },
  consolidating: { speed: 0.18, contract: 0.35, scatter: 0, wave: 1, bright: 0.75, face: 0.7, spark: 0 },
  pruning: { speed: 0.2, contract: 0, scatter: 1, wave: 0.3, bright: 0.65, face: 0.65, spark: 0 },
  sleeping: { speed: 0.07, contract: 0, scatter: 0, wave: 0.4, bright: 0.38, face: 0.5, spark: 0 },
  understanding: { speed: 0.8, contract: 0.4, scatter: 0, wave: 0.1, bright: 1.1, face: 1, spark: 0.2 },
  digesting: { speed: 0.3, contract: 0.35, scatter: 0, wave: 0.7, bright: 0.85, face: 0.9, spark: 0 },
  feeding: { speed: 0.8, contract: 0.6, scatter: 0, wave: 0.3, bright: 1.2, face: 1.05, spark: 0.8 },
  listening: { speed: 0.4, contract: 0.2, scatter: 0, wave: 0.1, bright: 1.1, face: 1.1, spark: 0.1 },
  exploring: { speed: 0.55, contract: 0, scatter: 0.4, wave: 0.2, bright: 1.0, face: 1, spark: 0.6 },
  orienting: { speed: 0.35, contract: 0.3, scatter: 0, wave: 0.05, bright: 1.05, face: 1.1, spark: 0 },
  startled: { speed: 2.2, contract: 0.9, scatter: 0.6, wave: 0, bright: 1.4, face: 0.8, spark: 0 },
};

function radialTexture(inner = "rgba(255,255,255,1)", outer = "rgba(255,255,255,0)", size = 256) {
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const g = c.getContext("2d")!;
  const grad = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  grad.addColorStop(0, inner);
  grad.addColorStop(0.55, inner.replace(/[\d.]+\)$/, "0.45)"));
  grad.addColorStop(1, outer);
  g.fillStyle = grad;
  g.fillRect(0, 0, size, size);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function makeStars(count: number) {
  const pos = new Float32Array(count * 3);
  const col = new Float32Array(count * 3);
  const c = new THREE.Color();
  for (let i = 0; i < count; i++) {
    const r = 60 + Math.random() * 160;
    const th = Math.random() * Math.PI * 2;
    const ph = Math.acos(2 * Math.random() - 1);
    pos.set([r * Math.sin(ph) * Math.cos(th), r * Math.cos(ph), r * Math.sin(ph) * Math.sin(th)], i * 3);
    c.setHSL(0.55 + Math.random() * 0.2 - (Math.random() < 0.15 ? 0.45 : 0), 0.4, 0.6 + Math.random() * 0.4);
    col.set([c.r, c.g, c.b], i * 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const mat = new THREE.PointsMaterial({
    size: 0.9, vertexColors: true, transparent: true, opacity: 0.9,
    depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true,
    map: radialTexture(),
  });
  return new THREE.Points(geo, mat);
}

const AURA_VERT = /* glsl */ `
  attribute float aRadius; attribute float aTheta; attribute float aPhi;
  attribute float aSpeed; attribute float aSeed;
  uniform float uPhase; uniform float uContract; uniform float uScatter; uniform float uWave;
  uniform float uPulse; uniform float uSize; uniform float uPixelRatio; uniform float uSpark; uniform float uTime;
  varying float vAlpha; varying float vMix;
  void main() {
    float ang = aTheta + uPhase * aSpeed;
    float inflow = fract(aSeed * 7.13 - uPhase * 0.35);
    float r = mix(aRadius, 0.55 + inflow * aRadius, uContract);
    float leaving = step(0.6, aSeed) * fract(aSeed * 13.7 + uPhase * 0.15);
    r += uScatter * leaving * 3.5;
    r += uWave * 0.22 * sin(aPhi * 6.0 + uPhase * 1.7 + aSeed * 3.0);
    r *= 1.0 + 0.05 * uPulse;
    vec3 p = vec3(r * sin(aPhi) * cos(ang), r * cos(aPhi) * 0.8, r * sin(aPhi) * sin(ang));
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_Position = projectionMatrix * mv;
    float twinkle = 1.0 + uSpark * 1.5 * step(0.93, fract(aSeed * 91.0 + uTime * 0.9));
    gl_PointSize = uSize * uPixelRatio * (0.5 + aSeed) * twinkle * (24.0 / -mv.z);
    vAlpha = (1.0 - uScatter * leaving * 0.9) * (0.35 + 0.65 * (1.0 - inflow * uContract * 0.6));
    vMix = aSeed;
  }`;

const AURA_FRAG = /* glsl */ `
  uniform vec3 uColorA; uniform vec3 uColorB; uniform float uBright;
  varying float vAlpha; varying float vMix;
  void main() {
    float d = length(gl_PointCoord - 0.5);
    float a = smoothstep(0.5, 0.0, d);
    vec3 col = mix(uColorA, uColorB, vMix) * uBright;
    gl_FragColor = vec4(col, a * vAlpha);
  }`;

function makeAura(count: number) {
  const geo = new THREE.BufferGeometry();
  const r = new Float32Array(count), th = new Float32Array(count), ph = new Float32Array(count);
  const sp = new Float32Array(count), sd = new Float32Array(count);
  for (let i = 0; i < count; i++) {
    r[i] = 1.25 + Math.pow(Math.random(), 1.6) * 1.3;
    th[i] = Math.random() * Math.PI * 2;
    ph[i] = Math.acos(2 * Math.random() - 1);
    sp[i] = (0.4 + Math.random()) * (Math.random() < 0.5 ? 1 : -0.6);
    sd[i] = Math.random();
  }
  geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(count * 3), 3));
  geo.setAttribute("aRadius", new THREE.BufferAttribute(r, 1));
  geo.setAttribute("aTheta", new THREE.BufferAttribute(th, 1));
  geo.setAttribute("aPhi", new THREE.BufferAttribute(ph, 1));
  geo.setAttribute("aSpeed", new THREE.BufferAttribute(sp, 1));
  geo.setAttribute("aSeed", new THREE.BufferAttribute(sd, 1));
  const mat = new THREE.ShaderMaterial({
    vertexShader: AURA_VERT,
    fragmentShader: AURA_FRAG,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    uniforms: {
      uPhase: { value: 0 }, uContract: { value: 0 }, uScatter: { value: 0 }, uWave: { value: 0 },
      uPulse: { value: 0 }, uSize: { value: 2.2 }, uPixelRatio: { value: 1 }, uSpark: { value: 0 },
      uTime: { value: 0 }, uBright: { value: 1 },
      uColorA: { value: new THREE.Color() }, uColorB: { value: new THREE.Color() },
    },
  });
  geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 8);
  return new THREE.Points(geo, mat);
}

function arc(radius: number, width: number, start: number, length: number) {
  return new THREE.RingGeometry(radius, radius + width, 96, 1, start, Math.max(0.0001, length));
}

const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

export default function SpaceScene({ state }: { state: EmberState | null }) {
  const mount = useRef<HTMLDivElement>(null);
  const stateRef = useRef<EmberState | null>(state);
  stateRef.current = state;

  useEffect(() => {
    const el = mount.current!;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(el.clientWidth, el.clientHeight);
    renderer.setClearColor(0x020208);
    el.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(50, el.clientWidth / el.clientHeight, 0.1, 500);
    camera.position.set(0, 0.2, 13);
    // Ember sits in the upper part of the screen: what it thinks and says is written under it
    const frame = () => {
      const w = el.clientWidth, h = el.clientHeight;
      camera.setViewOffset(w, h, 0, Math.round(h * 0.2), w, h);
    };
    frame();

    // --- background ---------------------------------------------------------
    const stars = makeStars(7000);
    scene.add(stars);
    const nebulaTex = radialTexture("rgba(255,255,255,0.9)");
    const nebulae: THREE.Sprite[] = [];
    for (let i = 0; i < 4; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({
        map: nebulaTex, transparent: true, opacity: 0.12, depthWrite: false, blending: THREE.AdditiveBlending,
      }));
      const a = (i / 4) * Math.PI * 2 + 0.6;
      s.position.set(Math.cos(a) * 70, (i - 1.5) * 14, -90 + Math.sin(a) * 30);
      s.scale.setScalar(60 + i * 15);
      scene.add(s);
      nebulae.push(s);
    }

    // --- Ember --------------------------------------------------------------
    const ember = new THREE.Group();
    scene.add(ember);

    const halo = new THREE.Sprite(new THREE.SpriteMaterial({
      map: radialTexture(), transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending,
    }));
    halo.scale.setScalar(4.4);
    ember.add(halo);

    const faceMat = new THREE.SpriteMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      alphaMap: radialTexture("rgba(255,255,255,1)", "rgba(0,0,0,1)"),
    });
    const face = new THREE.Sprite(faceMat);
    face.scale.setScalar(2.1);
    ember.add(face);

    const aura = makeAura(2600);
    aura.scale.setScalar(0.85);
    ember.add(aura);
    const auraU = (aura.material as THREE.ShaderMaterial).uniforms;
    auraU.uPixelRatio.value = renderer.getPixelRatio();

    // Process S: sleep-pressure arc, with H+ (fall asleep) and H- (wake) markers
    const rings = new THREE.Group();
    ember.add(rings);
    const track = new THREE.Mesh(arc(2.95, 0.02, 0, Math.PI * 2),
      new THREE.MeshBasicMaterial({ color: 0x334055, transparent: true, opacity: 0.5, side: THREE.DoubleSide }));
    const pressureMat = new THREE.MeshBasicMaterial({ color: 0x88aaff, transparent: true, opacity: 0.85,
      side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false });
    const pressure = new THREE.Mesh(arc(2.94, 0.045, Math.PI / 2, 0.01), pressureMat);
    const dotTex = radialTexture();
    const mkDot = (color: number, size: number) => {
      const d = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex, color, transparent: true,
        depthWrite: false, blending: THREE.AdditiveBlending }));
      d.scale.setScalar(size);
      return d;
    };
    const hiDot = mkDot(0xff7a59, 0.28);
    const loDot = mkDot(0x7dffb5, 0.22);
    rings.add(track, pressure, hiDot, loDot);

    // Process C: a sun/moon orbiting once per Ember day
    const orbit = new THREE.Mesh(arc(3.35, 0.008, 0, Math.PI * 2),
      new THREE.MeshBasicMaterial({ color: 0x2a3350, transparent: true, opacity: 0.6, side: THREE.DoubleSide }));
    const sun = mkDot(0xffd27a, 0.55);
    rings.add(orbit, sun);

    // small labels that show when the pointer is over a dot or the ring, so the
    // dots read as what they are and not as planets
    const labels: THREE.Sprite[] = [];
    const mkLabel = (text: string) => {
      const d = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, depthTest: false }));
      d.renderOrder = 10;
      d.visible = false;
      labels.push(d);
      setLabel(d, text);
      rings.add(d);
      return d;
    };
    const setLabel = (d: THREE.Sprite, text: string) => {
      if (d.userData.text === text) return;
      d.userData.text = text;
      const c = document.createElement("canvas");
      const g = c.getContext("2d")!;
      const font = "500 30px system-ui, sans-serif";
      g.font = font;
      c.width = Math.ceil(g.measureText(text).width) + 28;
      c.height = 46;
      g.font = font;
      g.fillStyle = "rgba(0,0,0,0.6)";
      g.beginPath();
      g.roundRect(0, 0, c.width, c.height, 12);
      g.fill();
      g.fillStyle = "rgba(235,240,255,0.92)";
      g.textBaseline = "middle";
      g.fillText(text, 14, c.height / 2 + 1);
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      const m = d.material as THREE.SpriteMaterial;
      m.map?.dispose();
      m.map = tex;
      m.needsUpdate = true;
      const h = 0.2;
      d.scale.set((h * c.width) / c.height, h, 1);
    };
    // places a label on the radius through angle a, pushed out past its text
    const putLabel = (d: THREE.Sprite, a: number, r: number) => {
      const half = d.scale.x / 2;
      d.position.set(Math.cos(a) * (r + half * Math.abs(Math.cos(a))),
        Math.sin(a) * (r + 0.12 * Math.abs(Math.sin(a))), 0.05);
    };
    const pressureLabel = mkLabel("Uyku basıncı");
    const hiLabel = mkLabel("Uykuya dalma eşiği");
    const loLabel = mkLabel("Uyanma eşiği");
    const sunLabel = mkLabel("İç saat: gündüz");

    let faceKey = "";
    const loader = new THREE.TextureLoader();
    const loadFace = (s: EmberState) => {
      const key = `${s.fingerprint}:${Math.round(Math.min(s.age_years, 5) * 8)}`;
      if (key === faceKey) return;
      faceKey = key;
      loader.load(`/api/face.png?size=384&k=${encodeURIComponent(key)}`, (tex) => {
        tex.colorSpace = THREE.SRGBColorSpace;
        faceMat.map?.dispose();
        faceMat.map = tex;
        faceMat.needsUpdate = true;
      });
    };

    // --- interaction --------------------------------------------------------
    const mouse = new THREE.Vector2();
    const hover = { x: -1e4, y: -1e4 };
    const tmpV = new THREE.Vector3();
    const onMove = (e: PointerEvent) => {
      const r = renderer.domElement.getBoundingClientRect();
      hover.x = e.clientX - r.left;
      hover.y = e.clientY - r.top;
      mouse.set(e.clientX / window.innerWidth - 0.5, e.clientY / window.innerHeight - 0.5);
    };
    const onResize = () => {
      camera.aspect = el.clientWidth / el.clientHeight;
      frame();
      camera.updateProjectionMatrix();
      renderer.setSize(el.clientWidth, el.clientHeight);
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("resize", onResize);

    // --- animation ----------------------------------------------------------
    const look: Look = { ...LOOKS.awake };
    const colA = new THREE.Color(), colB = new THREE.Color(), tmp = new THREE.Color();
    let phase = 0, beatPhase = 0, last = performance.now(), raf = 0, shownS = 0;
    let lastS = -1, lastHi = -1;

    const tick = () => {
      raf = requestAnimationFrame(tick);
      const now = performance.now();
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;
      const s = stateRef.current;
      const k = 1 - Math.exp(-dt * 2.5);

      const target = LOOKS[(s?.status as Status) ?? "awake"] ?? LOOKS.awake;
      (Object.keys(look) as (keyof Look)[]).forEach((key) => { look[key] = lerp(look[key], target[key], k); });

      const bpm = s?.bpm ?? 60;
      beatPhase += dt * (bpm / 60);
      const pulse = Math.pow(Math.max(0, Math.sin(beatPhase * Math.PI * 2)), 10);
      phase += dt * look.speed * (1 + (s?.mood.arousal ?? 0.3));

      // colours: DNA hue blended toward the mood
      const hue = s?.genome_hues?.[0] ?? 0.6;
      const m = MOOD_HUE_SHIFT[s?.mood.key ?? "calm"];
      const moodHue = m.h < 0 ? hue : m.h;
      colA.setHSL(hue, 0.75, 0.55);
      tmp.setHSL(moodHue, m.s, m.l);
      colA.lerp(tmp, 0.55);
      colB.setHSL((s?.genome_hues?.[1] ?? hue + 0.2) % 1, 0.6, 0.65).lerp(tmp, 0.3);
      if (s?.status === "consolidating") colB.lerp(tmp.setHSL(0.78, 0.7, 0.6), 0.6);

      auraU.uPhase.value = phase;
      auraU.uTime.value = now / 1000;
      auraU.uContract.value = look.contract;
      auraU.uScatter.value = look.scatter;
      auraU.uWave.value = look.wave;
      auraU.uSpark.value = look.spark;
      auraU.uBright.value = look.bright;
      auraU.uPulse.value = pulse;
      (auraU.uColorA.value as THREE.Color).lerp(colA, k);
      (auraU.uColorB.value as THREE.Color).lerp(colB, k);

      faceMat.opacity = Math.min(1, look.face);
      face.scale.setScalar(2.1 * (1 + 0.035 * pulse) * (0.95 + 0.05 * look.face));
      (halo.material as THREE.SpriteMaterial).color.lerp(colA, k);
      (halo.material as THREE.SpriteMaterial).opacity = 0.18 + 0.25 * look.bright + 0.1 * pulse;
      aura.rotation.y += dt * 0.05;

      if (s) {
        loadFace(s);
        // sleep pressure arc (S), filling clockwise from the top
        shownS = lerp(shownS, s.sleep_pressure, k);
        if (Math.abs(shownS - lastS) > 0.002) {
          lastS = shownS;
          pressure.geometry.dispose();
          pressure.geometry = arc(2.94, 0.045, Math.PI / 2 - shownS * Math.PI * 2, shownS * Math.PI * 2);
        }
        const [hi, lo] = s.thresholds;
        if (Math.abs(hi - lastHi) > 0.001) {
          lastHi = hi;
          const place = (d: THREE.Sprite, v: number) => {
            const a = Math.PI / 2 - v * Math.PI * 2;
            d.position.set(Math.cos(a) * 2.97, Math.sin(a) * 2.97, 0.01);
          };
          place(hiDot, hi);
          place(loDot, lo);
          putLabel(hiLabel, Math.PI / 2 - hi * Math.PI * 2, 3.6);
          putLabel(loLabel, Math.PI / 2 - lo * Math.PI * 2, 3.6);
        }
        const nearSleep = Math.min(1, Math.max(0, (s.sleep_pressure - lo) / Math.max(0.01, hi - lo)));
        pressureMat.color.setHSL(0.6 - 0.58 * nearSleep, 0.8, 0.6);
        // inner clock (C): midnight at the bottom, noon at the top
        const a = -Math.PI / 2 - s.day_phase * Math.PI * 2;
        sun.position.set(Math.cos(a) * 3.36, Math.sin(a) * 3.36, 0.02);
        (sun.material as THREE.SpriteMaterial).color.setHex(s.is_night ? 0x9fb8ff : 0xffd27a);
        sun.scale.setScalar(s.is_night ? 0.38 : 0.55);
        setLabel(sunLabel, s.is_night ? "İç saat: gece" : "İç saat: gündüz");
        putLabel(sunLabel, a, 3.75);
        // hover: the closest dot under the pointer, else the ring itself
        const rect = renderer.domElement.getBoundingClientRect();
        const toScreen = (p: THREE.Vector3) => {
          p.project(camera);
          return [(p.x + 1) / 2 * rect.width, (1 - p.y) / 2 * rect.height];
        };
        const at = (o: THREE.Object3D) => toScreen(o.getWorldPosition(tmpV));
        let active: THREE.Sprite | null = null;
        let best = 26;
        for (const [dot, label] of [[hiDot, hiLabel], [loDot, loLabel], [sun, sunLabel]] as const) {
          const [x, y] = at(dot);
          const d = Math.hypot(x - hover.x, y - hover.y);
          if (d < best) { best = d; active = label; }
        }
        if (!active) {
          rings.updateMatrixWorld();
          const [cx, cy] = toScreen(rings.localToWorld(tmpV.set(0, 0, 0)));
          const [rx, ry] = toScreen(rings.localToWorld(tmpV.set(2.95, 0, 0)));
          const d = Math.hypot(hover.x - cx, hover.y - cy);
          if (Math.abs(d - Math.hypot(rx - cx, ry - cy)) < 14) {
            active = pressureLabel;
            const pa = Math.atan2(-(hover.y - cy), hover.x - cx);
            pressureLabel.position.set(Math.cos(pa) * 2.55, Math.sin(pa) * 2.55, 0.05);
          }
        }
        labels.forEach((l) => { l.visible = l === active; });
        renderer.domElement.style.cursor = active ? "help" : "";
      }

      stars.rotation.y += dt * 0.004;
      stars.rotation.x += dt * 0.001;
      nebulae.forEach((n, i) => {
        (n.material as THREE.SpriteMaterial).color.setHSL(((s?.genome_hues?.[i % 3] ?? 0.6) + i * 0.07) % 1, 0.6, 0.5);
      });

      camera.position.x = lerp(camera.position.x, mouse.x * 1.2 + Math.sin(now / 9000) * 0.4, 0.03);
      camera.position.y = lerp(camera.position.y, -mouse.y * 0.8 + 0.2, 0.03);
      camera.lookAt(0, 0, 0);
      rings.quaternion.copy(camera.quaternion);
      renderer.render(scene, camera);
    };
    tick();

    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("resize", onResize);
      scene.traverse((o) => {
        const obj = o as THREE.Mesh;
        obj.geometry?.dispose?.();
        const mats = Array.isArray(obj.material) ? obj.material : obj.material ? [obj.material] : [];
        mats.forEach((mm) => {
          (mm as THREE.SpriteMaterial).map?.dispose();
          mm.dispose();
        });
      });
      renderer.dispose();
      el.removeChild(renderer.domElement);
    };
  }, []);

  return <div ref={mount} className="scene" aria-hidden="true" />;
}
