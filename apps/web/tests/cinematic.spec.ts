import { createHash } from "node:crypto";
import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("reduced motion keeps the complete landing usable and evidence views selectable", async ({
  page,
}, info) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(
    page.getByRole("button", { name: "Motion off" }),
  ).toHaveAttribute("aria-pressed", "false");
  await expect(page.locator(".specimen-plate img")).toBeVisible();
  const study = page.locator(".fingerprint-study");
  const asset = await study.locator("img").getAttribute("src");
  const bytes = await (await page.request.get(asset!)).body();
  await expect(study.locator("code")).toHaveText(createHash("sha256").update(bytes).digest("hex"));
  await page.getByRole("button", { name: "Its history", exact: true }).click();
  await expect(
    page.getByRole("heading", {
      name: "Signed image history",
    }),
  ).toBeVisible();
  await page.getByRole("button", { name: "The details", exact: true }).click();
  await expect(
    page.getByRole("heading", {
      name: "Processing clues",
    }),
  ).toBeVisible();
  await expect(page.locator(".hero-artwork")).toHaveAttribute(
    "data-scene-state",
    "poster",
  );
  await expect(page.locator("canvas")).toHaveCount(0);
  expect(
    (
      await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page
    .getByRole("heading", { name: "Saved investigations." })
    .scrollIntoViewIfNeeded();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  await page.screenshot({
    path: `../../.data/design-pass/landing-reduced-${info.project.name}.png`,
    fullPage: true,
  });
});

test("optical scene responds to motion controls and sleeps offscreen", async ({
  page,
}, info) => {
  test.setTimeout(90000);
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  await expect(page.getByRole("button", { name: "Motion on" })).toBeVisible();
  await page.getByRole("button", { name: "The details", exact: true }).click();
  const art = page.locator(".hero-artwork");
  if (info.project.use.viewport!.width < 768) {
    await expect(art).toHaveAttribute("data-scene-state", "poster");
    await expect(page.locator("canvas")).toHaveCount(0);
    return;
  }
  await expect(art).toHaveAttribute("data-scene-state", "ready", {
    timeout: 30000,
  });
  await expect(page.locator("canvas")).toHaveCount(1);
  await page.getByRole("button", { name: "Motion on" }).click();
  await expect(page.locator("canvas")).toHaveCount(0);
  await expect(art).toHaveAttribute("data-scene-state", "poster");
  await page.getByRole("button", { name: "Motion off" }).click();
  await art.scrollIntoViewIfNeeded();
  await expect(art).toHaveAttribute("data-scene-state", "ready", {
    timeout: 30000,
  });
  await page
    .getByRole("heading", { name: "Saved investigations." })
    .scrollIntoViewIfNeeded();
  // State-based: once offscreen, the renderer must stop advancing across 30 browser frames.
  await expect
    .poll(
      () =>
        page.locator(".optical-canvas").evaluate(
          (host: HTMLElement) =>
            new Promise<boolean>((resolve) => {
              const start = host.dataset.frames;
              let remaining = 30;
              const tick = () =>
                --remaining > 0 ? requestAnimationFrame(tick) : resolve(host.dataset.frames === start);
              requestAnimationFrame(tick);
            }),
        ),
      { timeout: 10000 },
    )
    .toBe(true);
  await art.scrollIntoViewIfNeeded();
  await page
    .locator("canvas")
    .evaluate((canvas) =>
      canvas.dispatchEvent(new Event("webglcontextlost", { cancelable: true })),
    );
  await expect(art).toHaveAttribute("data-scene-state", "unavailable");
  await expect(page.locator(".art-poster")).not.toHaveClass(
    /art-poster-hidden/,
  );
  await page.getByRole("link", { name: "Guide", exact: true }).click();
  await expect(page.locator("canvas")).toHaveCount(0);
});

test("motion choice survives navigation and reload with usable branding and an explicitly labeled illustration", async ({
  page,
  request,
}) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  await page.getByRole("button", { name: "Motion on" }).click();
  await page.getByRole("link", { name: "Guide", exact: true }).click();
  await page
    .locator("header")
    .getByRole("link", { name: "OriginScope home" })
    .click();
  await expect(
    page.getByRole("button", { name: "Motion off" }),
  ).toHaveAttribute("aria-pressed", "false");
  await page.reload();
  await expect(page.getByRole("button", { name: "Motion off" })).toBeVisible();
  await expect(page.locator("canvas")).toHaveCount(0);
  expect(await page.evaluate(() => Object.keys(localStorage))).toEqual([
    "originscope.motion",
  ]);
  await expect(page.locator("header .brand-symbol")).toBeVisible();
  await expect(page.locator(".specimen-plate")).toContainText("AI-generated illustration");
  await expect(page.locator('a[href="/samples/example-report.pdf"]')).toHaveCount(0);
  const zoom = page.getByRole("button", { name: "2× zoom" });
  await zoom.focus();
  await page.keyboard.press("Enter");
  await expect(zoom).toHaveAttribute("aria-pressed", "true");
  await page.keyboard.press("Enter");
  await expect(zoom).toHaveAttribute("aria-pressed", "false");
  await expect(page.getByRole("link", { name: "How to read a result" })).toHaveAttribute("href", "/guide#result");
  const icon = await request.get("/brand/icon-32.png");
  expect(icon.status()).toBe(200);
});

test("unavailable WebGL retains artwork and inspection entry", async ({
  page,
}, info) => {
  await page.addInitScript(() => {
    const original = HTMLCanvasElement.prototype.getContext;
    Object.defineProperty(HTMLCanvasElement.prototype, "getContext", {
      value: function (type: string, ...args: unknown[]) {
        if (type === "webgl" || type === "webgl2") return null;
        return Reflect.apply(original, this, [type, ...args]);
      },
    });
  });
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  await page.getByRole("button", { name: "The details", exact: true }).click();
  await expect(page.locator(".hero-artwork")).toHaveAttribute(
    "data-scene-state",
    info.project.use.viewport!.width < 768 ? "poster" : "unavailable",
  );
  await expect(page.locator(".art-poster")).toBeVisible();
  await expect(page.locator("canvas")).toHaveCount(0);
  await page
    .getByRole("link", { name: "Inspect an image", exact: true })
    .click();
  await expect(page.getByLabel("Select an image")).toBeVisible();
});
