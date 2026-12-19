import { test, expect } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

test("local landing performance sample", async ({ page }) => {
  const results = [];
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.addInitScript(() => {
    const metrics = { lcp: 0, cls: 0 };
    Object.assign(window, { originScopePerformance: metrics });
    new PerformanceObserver(list => {
      for (const entry of list.getEntries()) metrics.lcp = entry.startTime;
    }).observe({ type: "largest-contentful-paint", buffered: true });
    new PerformanceObserver(list => {
      for (const entry of list.getEntries()) {
        const shift = entry as PerformanceEntry & { value: number; hadRecentInput: boolean };
        if (!shift.hadRecentInput) metrics.cls += shift.value;
      }
    }).observe({ type: "layout-shift", buffered: true });
  });
  for (const viewport of [{ width: 390, height: 844 }, { width: 1440, height: 900 }]) {
    await page.setViewportSize(viewport);
    for (let i = 0; i < 5; i++) {
      await page.goto("/", { waitUntil: "load" });
      await expect(page.locator(".plate-image img")).toBeVisible();
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(500);
      results.push(await page.evaluate(() => {
        const metrics = (window as unknown as { originScopePerformance: { lcp: number; cls: number } }).originScopePerformance;
        const nav = performance.getEntriesByType("navigation")[0] as PerformanceNavigationTiming;
        return { width: innerWidth, height: innerHeight, lcp_ms: metrics.lcp, cls: metrics.cls, load_ms: nav.loadEventEnd };
      }));
    }
  }
  const output = path.resolve(process.cwd(), "../../.data/ui-redesign", process.env.SURVEY_LABEL ?? "survey");
  fs.mkdirSync(output, { recursive: true });
  fs.writeFileSync(path.join(output, "performance.json"), JSON.stringify({
    profile: "Local production server, Chromium headless, no network throttling, reduced motion. Five samples per viewport; not field p75 or INP.",
    samples: results,
  }, null, 2));
});
