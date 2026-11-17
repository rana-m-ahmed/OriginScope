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
  await expect(page.locator(".hero-artwork")).toHaveAttribute(
    "data-scene-state",
    "poster",
  );
  await expect(page.locator("canvas")).toHaveCount(0);
  await page.getByRole("button", { name: "Its history", exact: true }).click();
  await expect(
    page.getByRole("heading", {
      name: "A declaration deserves a closer look.",
    }),
  ).toBeVisible();
  await page.getByRole("button", { name: "The details", exact: true }).click();
  await expect(
    page.getByRole("heading", {
      name: "Look at what processing leaves behind.",
    }),
  ).toBeVisible();
  expect(
    (
      await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page
    .getByRole("heading", { name: "Start with one image." })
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
  await expect(art).toHaveAttribute("data-scene-state", "ready", {
    timeout: 30000,
  });
  await page
    .getByRole("heading", { name: "Keep the whole investigation." })
    .scrollIntoViewIfNeeded();
  await page.waitForTimeout(200);
  const frames = await page
    .locator(".optical-canvas")
    .getAttribute("data-frames");
  await page.waitForTimeout(400);
  expect(
    await page.locator(".optical-canvas").getAttribute("data-frames"),
  ).toBe(frames);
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
