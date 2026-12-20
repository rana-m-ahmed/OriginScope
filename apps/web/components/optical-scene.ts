import { flight } from "./flight";
import * as THREE from "three";

// The poster and both curved wings share a 700 × 460 orthographic frame.
export function createSpecimen(
  host: HTMLElement,
  maps: HTMLImageElement[],
  fail: () => void,
) {
  const canvas = document.createElement("canvas");
  const context = canvas.getContext("webgl2", {
    alpha: true,
    antialias: true,
    powerPreference: "low-power",
  });
  if (!context) return;
  const renderer = new THREE.WebGLRenderer({ canvas, context, alpha: true });
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-350, 350, 230, -230, 1, 1500);
  camera.position.z = 850;
  const model = new THREE.Group();
  scene.add(model);
  const [surface, grid] = maps.map((img) => {
    // SVG uploads can use the poster's CSS dimensions instead of its intrinsic
    // dimensions. Rasterize once at a bounded density before uploading to GL.
    const bitmap = document.createElement("canvas");
    const density = host.clientWidth < 500 ? 2 : 3;
    bitmap.width = 350 * density;
    bitmap.height = 460 * density;
    bitmap.getContext("2d")!.drawImage(img, 0, 0, bitmap.width, bitmap.height);
    return new THREE.CanvasTexture(bitmap);
  });
  const material = new THREE.ShaderMaterial({
    transparent: true,
    side: THREE.DoubleSide,
    uniforms: {
      surface: { value: surface },
      grid: { value: grid },
      cut: { value: 0 },
      light: { value: 0 },
    },
    vertexShader: `
      varying vec2 coords;
      varying float angle;
      void main(){
        coords=uv;
        angle=(normalMatrix*normal).x;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader: `
      uniform sampler2D surface, grid;
      uniform float cut,light;
      varying vec2 coords;
      varying float angle;
      void main(){
        vec4 texel=gl_FragCoord.x<cut ? texture2D(surface,coords) : texture2D(grid,coords);
        texel.rgb *= 1.0+0.22*sin(4.*angle+light);
        gl_FragColor=texel;
      }`,
  });
  const wing = new THREE.PlaneGeometry(350, 460, 70, 92);
  // Camber along the span and corrugation around the radiating veins.
  const points = wing.attributes.position;
  for (let i = 0; i < points.count; i++) {
    const x = points.getX(i) + 175,
      y = points.getY(i);
    const pleats = Math.cos(28 * Math.atan2(y, x));
    points.setXYZ(
      i,
      x,
      y,
      Math.sin(x / 105) * (34 + 5 * pleats) - y * x * 0.00044,
    );
  }
  wing.computeVertexNormals();
  const wings = [-1, 1].map((side) => {
    const mesh = new THREE.Mesh(wing, material);
    mesh.scale.x = side;
    model.add(mesh);
    return mesh;
  });

  const shell = new THREE.MeshStandardMaterial({
    color: 0x153872,
    metalness: 0.52,
    roughness: 0.36,
  });
  const joint = new THREE.SphereGeometry(1, 24, 16);
  function segment(
    x: number,
    y: number,
    width: number,
    length: number,
    z = 10,
  ) {
    const mesh = new THREE.Mesh(joint, shell);
    mesh.position.set(x, y, z);
    mesh.scale.set(width, length, width);
    model.add(mesh);
  }
  for (let i = 0; i < 9; i++) segment(0, -27 - i * 10, 9 - i * 0.58, 11);
  segment(0, 0, 13, 33);
  segment(0, 33, 9, 10);
  const antennae = [-1, 1].map((side) => {
    const curve = new THREE.QuadraticBezierCurve3(
      new THREE.Vector3(0, 35, 12),
      new THREE.Vector3(side * 24, 96, 58),
      new THREE.Vector3(side * 68, 128, 38),
    );
    const tube = new THREE.TubeGeometry(curve, 24, 1.12, 6);
    model.add(new THREE.Mesh(tube, shell));
    segment(side * 68, 128, 2.6, 4, 38);
    return tube;
  });
  scene.add(new THREE.HemisphereLight(0xb6efff, 0x468cff, 1.5));
  const rim = new THREE.DirectionalLight(0xbdeeff, 8);
  rim.position.set(2, 1, 1);
  scene.add(rim);

  // Scatter light along the outer contours in the mesh view. Depth varies
  // independently of the wing so the points separate as the model turns.
  const dust = new THREE.BufferGeometry();
  const locations = [];
  const colors = [];
  for (let i = 0; i < 1100; i++) {
    const y = Math.random() * 380 - 180;
    const edge =
      y > 0 ? 208 + 0.56 * y : 92 + Math.sqrt(205 ** 2 - (y + 23) ** 2) * 0.78;
    const x = edge + (Math.random() ** 2 - 0.25) * 110;
    if (x > 340) continue;
    locations.push(x, y, Math.random() * 120 - 60);
    const energy = Math.random() ** 3;
    colors.push(0.28 * energy, 0.76 * energy, energy);
  }
  dust.setAttribute("position", new THREE.Float32BufferAttribute(locations, 3));
  dust.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  const sparkle = new THREE.PointsMaterial({
    size: 1.65,
    vertexColors: true,
    transparent: true,
    opacity: 0.85,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const cloud = new THREE.Points(dust, sparkle);
  model.add(cloud);

  let targetX = 0,
    targetY = 0,
    frame = 0,
    previous = 0,
    stopped = false;
  const start = performance.now();
  function draw(now: number) {
    frame = 0;
    if (stopped || document.hidden) return;
    const pose = controller.sample();
    if (!pose.active) {
      canvas.remove();
      return;
    }
    frame = requestAnimationFrame(draw);
    const delta = Math.min(65, now - previous);
    if (delta < (innerWidth > 1024 ? 14 : 31)) return;
    const blend = 1 - Math.exp(-delta / 140);
    if (!pose.interactive) reset();
    model.rotation.z = pose.bank;
    previous = now;
    const t = (now - start) / 1000;
    model.rotation.x += (targetX - model.rotation.x) * blend;
    model.rotation.y += (targetY - model.rotation.y) * blend;
    model.position.y = 4 * Math.sin(t * 1.6);
    const fold =
      Math.abs(pose.bank) * 1.2 +
      0.16 +
      0.14 * Math.sin(t * 1.55) +
      0.5 * Math.exp(-t * 3);
    wings[0].rotation.y = fold;
    wings[1].rotation.y = -fold;
    cloud.rotation.y = -fold * 0.7;
    cloud.position.y = 6 * Math.sin(t);
    sparkle.opacity =
      0.85 *
      (1 - pose.travel) *
      Math.min(1, (100 - Number(host.dataset.split)) / 40);
    material.uniforms.light.value = t * 1.4 + pose.light;
    material.uniforms.cut.value =
      canvas.width *
      (pose.travel + ((1 - pose.travel) * Number(host.dataset.split)) / 100);
    try {
      renderer.render(scene, camera);
      if (!canvas.parentElement) host.append(canvas);
    } catch {
      cleanup();
      fail();
    }
  }
  function resize() {
    renderer.setPixelRatio(
      Math.min(devicePixelRatio, host.clientWidth < 500 ? 1.5 : 2),
    );
    renderer.setSize(host.clientWidth, host.clientHeight, false);
  }
  function move(event: PointerEvent) {
    const box = host.getBoundingClientRect();
    targetX = ((event.clientY - box.top) / box.height - 0.5) * 0.5;
    targetY = ((event.clientX - box.left) / box.width - 0.5) * 0.58;
  }
  function reset() {
    targetX = targetY = 0;
  }
  function visibility() {
    cancelAnimationFrame(frame);
    if (!document.hidden) frame = requestAnimationFrame(draw);
  }
  function lost() {
    cleanup();
    fail();
  }
  const controller = flight(host, canvas, () => {
    if (!frame && !stopped && !document.hidden)
      frame = requestAnimationFrame(draw);
  });
  const observer = new ResizeObserver(resize);
  observer.observe(host);
  host.addEventListener("pointermove", move);
  host.addEventListener("pointerleave", reset);
  canvas.addEventListener("webglcontextlost", lost);
  document.addEventListener("visibilitychange", visibility);
  function cleanup() {
    if (stopped) return;
    stopped = true;
    controller.dispose();
    observer.disconnect();
    cancelAnimationFrame(frame);
    host.removeEventListener("pointermove", move);
    host.removeEventListener("pointerleave", reset);
    canvas.removeEventListener("webglcontextlost", lost);
    document.removeEventListener("visibilitychange", visibility);
    [
      surface,
      grid,
      wing,
      joint,
      material,
      shell,
      dust,
      sparkle,
      ...antennae,
    ].forEach((resource) => resource.dispose());
    renderer.dispose();
    canvas.remove();
  }
  resize();
  visibility();
  return cleanup;
}
