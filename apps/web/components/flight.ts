// Poses are projected in CSS pixels in the same coordinate space as the hero.
const beats = [
  { id: "gallery", start: 0, end: 0.38, x: 0.81, scale: 0.35, bank: -0.19 },
  { id: "threshold", start: 0.38, end: 0.61, x: 0.79, scale: 0.24, bank: 0.12 },
  { id: "turn", start: 0.61, end: 0.81, x: 0.5, scale: 0.2, bank: 0.24 },
  { id: "specimen", start: 0.81, end: 1, x: 0.5, scale: 1, bank: 0 },
] as const;
function ease(x: number) {
  x = Math.max(0, Math.min(1, x));
  return x * x * (3 - 2 * x);
}
const mix = (a: number, b: number, t: number) => a + (b - a) * t;

export function flight(
  host: HTMLElement,
  canvas: HTMLCanvasElement,
  wake: () => void,
) {
  const root = host.closest<HTMLElement>(".landing")!;
  const find = (s: string) => root.querySelector<HTMLElement>(s)!;
  const anchor = find("#specimen-anchor"),
    rest = find("#rest-anchor"),
    hero = find(".specimen"),
    stage = find(".gallery-stage");
  const image = find(".plate-image");
  const sections = [
    ".es-hero",
    "#gallery",
    "#laboratory",
    "#optics",
    "#workflow",
    "#reading",
    "#rest",
  ].map(find);
  const protectedNodes = Array.from(
    root.querySelectorAll<HTMLElement>(
      ".es-hero-copy,#gallery .bridge,#gallery h2,#gallery dl>div,#laboratory .es-eyebrow,#laboratory h2,#reading .trust,#rest h2",
    ),
  );
  let dirty = true;
  let pose = { active: true, bank: 0, travel: 0, interactive: true, light: 0 };
  function refresh() {
    dirty = true;
    wake();
  }
  const observer = new ResizeObserver(refresh);
  [root, host, anchor, rest, ...sections].forEach((x) => observer.observe(x));
  window.addEventListener("scroll", refresh, { passive: true });
  window.addEventListener("resize", refresh);
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.position = "fixed";
  canvas.style.maxWidth = "none";
  canvas.style.willChange = "transform";
  function sample() {
    if (!dirty) return pose;
    dirty = false;
    const rect = host.getBoundingClientRect(),
      dest = anchor.getBoundingClientRect(),
      last = rest.getBoundingClientRect();
    const center = (r: DOMRect) => r.top + r.height / 2;
    const ox = rect.left + rect.width / 2,
      oy = center(rect);
    const desktop = innerWidth > 1024 && innerHeight > 480;
    const distance = center(dest) - oy;
    const start = sections[0].getBoundingClientRect().top;
    const t = desktop
      ? Math.max(
          0,
          Math.min(
            1,
            (-start - 30) /
              Math.max(1, center(dest) - start - innerHeight * 0.48),
          ),
        )
      : 0;
    const closing = desktop && last.top < innerHeight && last.bottom > 0;
    const end = ease((innerHeight - last.top) / Math.max(1, last.height));
    let x = ox,
      y = oy,
      w = rect.width,
      bank = 0;
    const travel = closing ? 1 : ease(t / 0.34);
    const heading = find("#gallery h2").getBoundingClientRect();
    const gap = (dest.top + heading.bottom) / 2;
    const stops = [oy + distance * 0.37, gap - 8, gap, center(dest)];
    for (const [i, beat] of beats.entries()) {
      const u = ease((t - beat.start) / (beat.end - beat.start));
      x = mix(x, innerWidth * beat.x, u);
      y = mix(y, stops[i], u);
      w = mix(w, dest.width * beat.scale, u);
      bank = mix(bank, beat.bank, u);
    }
    const approach = desktop
      ? ease((innerHeight * 0.46 - center(dest)) / Math.max(dest.height, 1))
      : 0;
    if (closing) {
      x = last.left + last.width / 2;
      y = center(last);
      w = last.width * (0.81 + 0.19 * end);
      bank = 0.12 * (1 - end);
    }
    // Constrain the swept rectangle before crossing any annotation or heading.
    if (desktop && t > 0 && !closing) {
      for (const node of protectedNodes) {
        const r = node.getBoundingClientRect();
        const dx = Math.max(r.left - x, x - r.right) - 20,
          dy = Math.max(r.top - y, y - r.bottom) - 20;
        w = Math.max(0, Math.min(w, Math.max(dx * 2, dy * 2.9)));
      }
    }
    // Hand off to the registered still while both wings are inside the viewport.
    // This keeps partially occluded WebGL layers away from the sticky header.
    const handoff = desktop && !closing ? ease(approach * 5) : 0;
    const active = handoff < 1 && w > 6 && y + w * 0.36 > 76 && y - w * 0.36 < innerHeight;
    canvas.style.opacity = String(1 - handoff);
    canvas.style.width = rect.width + "px";
    canvas.style.height = rect.height + "px";
    canvas.style.transform =
      "translate3d(" +
      (x - rect.width / 2) +
      "px," +
      (y - rect.height / 2) +
      "px,0) scale(" +
      w / rect.width +
      ")";
    canvas.style.visibility = active ? "visible" : "hidden";
    hero.style.setProperty("--chrome", String(1 - ease(t / 0.15)));
    host.querySelector("input")!.inert = t > 0.15;
    anchor.style.opacity = String(desktop && !closing ? handoff : 1);
    rest.classList.toggle("displaced", closing);
    stage.style.setProperty("--illumination", String(0.6 + 0.4 * t));
    const focus = ease(
      (image.getBoundingClientRect().top / innerHeight - 0.34) / 0.46,
    );
    image.style.setProperty(
      "--approach",
      String(desktop ? 1 + 1.25 * focus : 1),
    );
    pose = { active, travel, bank, interactive: t < 0.1, light: approach };
    return pose;
  }
  return {
    sample,
    dispose() {
      observer.disconnect();
      window.removeEventListener("scroll", refresh);
      window.removeEventListener("resize", refresh);
      anchor.style.removeProperty("opacity");
      rest.classList.remove("displaced");
      hero.style.removeProperty("--chrome");
      image.style.removeProperty("--approach");
      host.querySelector("input")!.inert = false;
    },
  };
}
