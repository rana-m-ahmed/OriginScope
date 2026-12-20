import { createHash } from "node:crypto";
import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("the specimen comparison works by keyboard and retains its position when paused", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  const slider = page.getByRole("slider", { name: "Compare texture and mesh" });
  const webgl = await page.evaluate(() => Boolean(document.createElement("canvas").getContext("webgl2")));
  if (webgl) await expect(page.locator(".model canvas")).toBeVisible({ timeout: 15000 });
  await slider.press("ArrowRight");
  await expect(slider).toHaveValue("51");
  await page.getByRole("button", { name: "Motion on" }).click();
  await expect(page.locator(".model canvas")).toHaveCount(0);
  await expect(page.locator(".model-poster")).toBeVisible();
  await expect(slider).toHaveValue("51");
  await slider.press("Home");
  await expect(slider).toHaveAttribute("aria-valuetext", "0% texture, 100% mesh");
  await slider.press("End");
  await expect(slider).toHaveAttribute("aria-valuetext", "100% texture, 0% mesh");
});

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
  await page.getByRole("button", { name: "History", exact: true }).click();
  await expect(
    page.getByRole("heading", {
      name: "Signed image history",
    }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Pixels", exact: true }).click();
  await expect(
    page.getByRole("heading", {
      name: "Processing clues",
    }),
  ).toBeVisible();
  await expect(page.locator(".measured-plate .measurement-window")).toHaveCount(5);
  await expect(page.locator(".measured-values li")).toHaveCount(5);
  await page.locator(".measured-values").scrollIntoViewIfNeeded();
  await expect(page.locator("canvas")).toHaveCount(0);
  expect(
    (
      await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page
    .getByRole("heading", { name: "From findings to a clear report." })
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

test("evidence plate lenses reveal image detail and respect motion controls", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  const plate = page.locator(".evidence-plate");
  const zoom = plate.getByRole("button", { name: "2× zoom" });
  await plate.getByRole("button", { name: "Pixels", exact: true }).click();
  await expect(zoom).toHaveAttribute("aria-pressed", "true");
  await expect(plate.locator(".plate-reading")).toContainText("2× view");
  await plate.getByRole("button", { name: "History", exact: true }).click();
  await expect(zoom).toHaveAttribute("aria-pressed", "false");
  await expect(plate.locator(".plate-reading")).toContainText("Is there a signed record?");
  await page.getByRole("button", { name: "Motion on" }).click();
  await expect(page.locator(".landing")).toHaveAttribute("data-motion", "off");
  await zoom.click();
  await expect(plate.locator(".plate-image img")).toHaveCSS("transition-duration", "0s");
  await page.getByRole("button", { name: "Motion off" }).click();
  await expect(page.locator(".landing")).toHaveAttribute("data-motion", "on");
  await page.getByRole("button", { name: "Pixels", exact: true }).click();
  await expect(page.locator(".measured-values li")).toHaveCount(5);
  await page.locator(".measured-values").scrollIntoViewIfNeeded();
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

test("unavailable WebGL retains measurements and inspection entry", async ({ page }) => {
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
  await page.getByRole("button", { name: "Pixels", exact: true }).click();
  await expect(page.locator(".measured-plate img")).toBeVisible();
  await expect(page.locator(".measured-values li")).toHaveCount(5);
  await page.locator(".measured-values").scrollIntoViewIfNeeded();
  await expect(page.locator("canvas")).toHaveCount(0);
  await page
    .getByRole("link", { name: "Inspect an image", exact: true })
    .first()
    .click();
  await expect(page.getByLabel("Select an image")).toBeVisible();
});
