import * as THREE from "three";

/** Decorative, local-only optics. The renderer sleeps after its entrance settles. */
export function createOpticalScene(
  host: HTMLDivElement,
  onReady: () => void,
  onFailure: () => void,
) {
  let renderer: THREE.WebGLRenderer;
  try {
    renderer = new THREE.WebGLRenderer({
      alpha: true,
      antialias: true,
      powerPreference: "low-power",
    });
  } catch {
    onFailure();
    return () => {};
  }
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  const canvas = renderer.domElement;
  host.appendChild(canvas);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 50);
  camera.position.set(4.8, 2.4, 7.7);
  camera.lookAt(0, 0, 0);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const room = new THREE.Scene();
  room.background = new THREE.Color(0x080706);
  const stripGeometry = new THREE.PlaneGeometry(2, 10);
  const stripMaterial = new THREE.MeshBasicMaterial({ color: 0xffecd3 });
  for (const position of [
    [-5, 3, 4],
    [5, 2, -2],
  ]) {
    const strip = new THREE.Mesh(stripGeometry, stripMaterial);
    strip.position.set(position[0], position[1], position[2]);
    strip.lookAt(0, 0, 0);
    room.add(strip);
  }
  const environment = pmrem.fromScene(room, 0.04);
  scene.environment = environment.texture;
  stripGeometry.dispose();
  stripMaterial.dispose();
  pmrem.dispose();

  const assembly = new THREE.Group();
  assembly.rotation.set(0.12, -0.13, -0.35);
  scene.add(assembly);
  const bronze = new THREE.MeshStandardMaterial({
    color: 0xa67b50,
    metalness: 1,
    roughness: 0.27,
    envMapIntensity: 1.1,
  });
  const edge = new THREE.MeshStandardMaterial({
    color: 0xd7b58a,
    metalness: 1,
    roughness: 0.19,
  });
  const black = new THREE.MeshStandardMaterial({
    color: 0x171411,
    metalness: 0.65,
    roughness: 0.4,
  });
  const glass = new THREE.MeshPhysicalMaterial({
    color: 0xf0dfc2,
    transmission: 0.98,
    transparent: true,
    opacity: 0.24,
    thickness: 0.25,
    roughness: 0.035,
    metalness: 0,
    ior: 1.5,
    envMapIntensity: 0.7,
    attenuationColor: new THREE.Color(0xb99c76),
    attenuationDistance: 1.5,
  });
  const parts: THREE.Group[] = [];
  for (let index = 0; index < 3; index++) {
    const part = new THREE.Group();
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(1.37, 0.075, 12, 96),
      bronze,
    );
    part.add(ring);
    const rim = new THREE.Mesh(
      new THREE.TorusGeometry(1.39, 0.015, 8, 96),
      edge,
    );
    rim.position.z = 0.07;
    part.add(rim);
    const lens = new THREE.Mesh(new THREE.SphereGeometry(1.3, 48, 24), glass);
    lens.scale.z = 0.28;
    part.add(lens);
    if (index === 1) {
      const aperture = new THREE.Mesh(
        new THREE.RingGeometry(0.44, 1.27, 64),
        black,
      );
      aperture.position.z = -0.18;
      part.add(aperture);
      for (let blade = 0; blade < 8; blade++) {
        const seam = new THREE.Mesh(
          new THREE.BoxGeometry(0.015, 0.7, 0.025),
          bronze,
        );
        const angle = (blade * Math.PI) / 4;
        seam.position.set(
          Math.sin(angle) * 0.78,
          Math.cos(angle) * 0.78,
          -0.165,
        );
        seam.rotation.z = -angle + 0.5;
        part.add(seam);
      }
    }
    part.position.z = (index - 1) * 1.65;
    parts.push(part);
    assembly.add(part);
  }
  scene.add(new THREE.HemisphereLight(0xffedcf, 0x151210, 1));
  const light = new THREE.DirectionalLight(0xffdfb4, 3);
  light.position.set(-3, 4, 5);
  scene.add(light);

  let frame = 0;
  let disposed = false;
  let failed = false;
  let visible = true;
  let frames = 0;
  let start = 0;
  let previous = 0;
  let targetX = 0.12;
  let targetY = -0.13;
  let entranceDone = false;

  function draw(time: number) {
    frame = 0;
    if (disposed || failed || !visible || document.hidden) return;
    if (time - previous < 32) {
      frame = requestAnimationFrame(draw);
      return;
    }
    previous = time;
    if (!start) start = time;
    const progress = Math.min((time - start) / 2600, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    parts.forEach((part, index) => {
      part.position.z = (index - 1) * (1.65 + (1 - eased) * 0.6);
    });
    assembly.rotation.x += (targetX - assembly.rotation.x) * 0.09;
    assembly.rotation.y += (targetY - assembly.rotation.y) * 0.09;
    try {
      renderer.render(scene, camera);
      host.dataset.frames = String(++frames);
      if (frames === 1) onReady();
    } catch {
      failed = true;
      onFailure();
      return;
    }
    entranceDone = progress === 1;
    if (
      !entranceDone ||
      Math.abs(targetX - assembly.rotation.x) > 0.001 ||
      Math.abs(targetY - assembly.rotation.y) > 0.001
    )
      schedule();
  }
  function schedule() {
    if (!disposed && !failed && visible && !document.hidden && !frame)
      frame = requestAnimationFrame(draw);
  }
  function resize() {
    if (disposed || failed) return;
    const { width, height } = host.getBoundingClientRect();
    if (!width || !height) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    schedule();
  }
  function pointer(event: PointerEvent) {
    if (event.pointerType !== "mouse") return;
    const bounds = host.getBoundingClientRect();
    targetX =
      0.12 + ((event.clientY - bounds.top) / bounds.height - 0.5) * 0.12;
    targetY =
      -0.13 + ((event.clientX - bounds.left) / bounds.width - 0.5) * 0.18;
    schedule();
  }
  function reset() {
    targetX = 0.12;
    targetY = -0.13;
    schedule();
  }
  function visibility() {
    if (document.hidden) {
      cancelAnimationFrame(frame);
      frame = 0;
    } else schedule();
  }
  function lost(event: Event) {
    event.preventDefault();
    failed = true;
    cancelAnimationFrame(frame);
    frame = 0;
    onFailure();
  }
  const resizeObserver = new ResizeObserver(resize);
  resizeObserver.observe(host);
  const intersection = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (visible) schedule();
    else {
      cancelAnimationFrame(frame);
      frame = 0;
    }
  });
  intersection.observe(host);
  host.addEventListener("pointermove", pointer);
  host.addEventListener("pointerleave", reset);
  canvas.addEventListener("webglcontextlost", lost);
  document.addEventListener("visibilitychange", visibility);
  resize();

  return () => {
    disposed = true;
    cancelAnimationFrame(frame);
    resizeObserver.disconnect();
    intersection.disconnect();
    host.removeEventListener("pointermove", pointer);
    host.removeEventListener("pointerleave", reset);
    canvas.removeEventListener("webglcontextlost", lost);
    document.removeEventListener("visibilitychange", visibility);
    scene.traverse((object) => {
      if (object instanceof THREE.Mesh) object.geometry.dispose();
    });
    [bronze, edge, black, glass].forEach((material) => material.dispose());
    environment.dispose();
    renderer.dispose();
    canvas.remove();
  };
}
