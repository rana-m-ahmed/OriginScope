import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import fs from "node:fs";
import path from "node:path";

const owned = JSON.parse(
  fs.readFileSync(
    path.resolve(
      process.cwd(),
      "../../docs/implementation_reports/sample-consumer-report/report.json",
    ),
    "utf8",
  ),
);
const image = Buffer.from(owned.display_image.data, "base64");

test("visual report supports evidence inspection, accessible zoom, downloads and access expiry", async ({
  page,
}, info) => {
  test.setTimeout(120000);
  await page.clock.install();
  let receipt: { evidence_id: string; access_token: string } | undefined;
  try {
    await page.goto("/analyze");
    await page.getByLabel("Select an image").setInputFiles({
      name: "owned-qa.jpg",
      mimeType: "image/jpeg",
      buffer: image,
    });
    const upload = page.waitForResponse(
      (r) =>
        r.url().endsWith("/api/v1/evidence") && r.request().method() === "POST",
    );
    await page.getByRole("button", { name: "Upload and inspect" }).click();
    receipt = await (await upload).json();
    await expect(
      page
        .getByRole("region", { name: "Analysis", exact: true })
        .getByRole("status"),
    ).toHaveText(/^(Complete|Partially complete)$/, { timeout: 45000 });
    await page.getByRole("button", { name: "Generate report" }).click();
    const open = page.getByRole("link", {
      name: "Open visual report",
      exact: true,
    });
    await expect(open).toBeVisible({ timeout: 45000 });
    await open.click();
    await expect(page).toHaveURL(/\/reports\/[\w-]+$/);
    await expect(
      page.getByRole("heading", {
        level: 1,
        name: "Unclear",
      }),
    ).toBeVisible();
    await expect(page.locator(".report-brief > section")).toHaveCount(3);
    await expect(page.locator("#support")).toContainText("Evidence in favour");
    await expect(page.locator("#challenge")).toContainText("Evidence against");
    await expect(page.locator(".reading-map svg rect")).toHaveCount(6);
    await expect(page.locator(".reading-map .reader-chart-rows li")).toHaveCount(5);
    await expect(page.locator(".reading-coverage a")).toHaveCount(8);
    await page.locator(".reading-coverage a").first().click();
    await expect(page.locator(".reading-appendix")).toHaveAttribute("open", "");
    const checks = page.locator("#checks");
    await expect(checks.getByRole("heading", { name: "Requested checks" })).toBeVisible();
    await expect(
      checks.getByRole("heading", { name: "Soko-786 AI detector" }),
    ).toBeVisible();
    const reader = page.locator(".investigation");
    await expect(reader.locator(".reader-photo img")).toBeVisible();
    await reader.locator(".reader-evidence-row").first().click();
    const drawer = page.getByRole("dialog", { name: "Signed source history" });
    await expect(
      drawer.getByRole("heading", { name: "Alternative viewpoint" }),
    ).toBeVisible();
    await drawer.getByRole("button", { name: "Close evidence" }).click();
    const enlarge = page.getByRole("button", { name: "Enlarge image preview" });
    await enlarge.click();
    const zoom = page.getByRole("dialog", {
      name: "Image preview",
      exact: true,
    });
    await zoom.getByRole("button", { name: "Zoom in", exact: true }).click();
    await expect(zoom.getByText("150%", { exact: true })).toBeVisible();
    await page.keyboard.press("0");
    await expect(zoom.getByText("100%", { exact: true })).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(enlarge).toBeFocused();
    await page
      .getByRole("navigation", { name: "Report sections" })
      .getByRole("link", { name: /Measurements/ })
      .click();
    await page
      .getByText("How can camera and AI images behave alike?", { exact: true })
      .click();
    await expect(
      page.getByText("These are hypothetical explanations", { exact: false }),
    ).toBeVisible();
    const audit = await new AxeBuilder({ page })
      .include(".investigation")
      .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
      .analyze();
    expect(audit.violations).toEqual([]);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page
      .getByText("How can camera and AI images behave alike?", { exact: true })
      .click();
    await page.evaluate(() => window.scrollTo(0, 0));
    await expect(page.locator(".reader-masthead")).toBeInViewport();
    await page.screenshot({
      path: path.resolve(
        process.cwd(),
        `../../.data/editorial-viewer-${info.project.name}.png`,
      ),
      fullPage: true,
    });
    await page.screenshot({
      path: path.resolve(
        process.cwd(),
        `../../.data/editorial-viewer-${info.project.name}-viewport.png`,
      ),
    });
    const download = page.waitForEvent("download");
    await reader
      .getByRole("button", { name: "Download PDF", exact: true })
      .click();
    expect((await download).suggestedFilename()).toBe("originscope-report.pdf");
    await expect(reader.getByRole("status")).toHaveText(
      "Downloaded and checksum verified.",
    );
    const id = new URL(page.url()).pathname.split("/").pop();
    await page.route(`**/api/v1/reports/${id}`, (route) =>
      route.fulfill({
        status: 401,
        contentType: "application/json",
        body: JSON.stringify({
          code: "AUTH_REQUIRED",
          message: "Expired",
          trace_id: "qa",
          retryable: false,
        }),
      }),
    );
    await page.clock.fastForward(31000);
    await expect(
      page.getByRole("heading", { name: "Report unavailable" }),
    ).toBeVisible();
    await expect(reader.locator(".reader-photo img")).toHaveCount(0);
    const keys = await page.evaluate(() => [
      ...Object.keys(localStorage),
      ...Object.keys(sessionStorage),
    ]);
    expect(keys.every((key) => key === "originscope.motion")).toBe(true);
  } finally {
    if (receipt)
      await page.request.delete(`/api/v1/evidence/${receipt.evidence_id}`, {
        headers: { Authorization: `Bearer ${receipt.access_token}` },
      });
  }
});

test("report reader refuses a corrupt picture and explains lost in-memory access on reload", async ({
  page,
}) => {
  test.setTimeout(120000);
  let receipt: { evidence_id: string; access_token: string } | undefined;
  try {
    await page.goto("/analyze");
    await page.getByLabel("Select an image").setInputFiles({
      name: "owned-qa.jpg",
      mimeType: "image/jpeg",
      buffer: image,
    });
    const upload = page.waitForResponse(
      (r) =>
        r.url().endsWith("/api/v1/evidence") && r.request().method() === "POST",
    );
    await page.getByRole("button", { name: "Upload and inspect" }).click();
    receipt = await (await upload).json();
    await expect(
      page
        .getByRole("region", { name: "Analysis", exact: true })
        .getByRole("status"),
    ).toHaveText(/^(Complete|Partially complete)$/, { timeout: 45000 });
    await page.getByRole("button", { name: "Generate report" }).click();
    await expect(
      page.getByRole("link", { name: "Open visual report", exact: true }),
    ).toBeVisible({ timeout: 45000 });
    await page.route("**/api/v1/reports/*/document", async (route) => {
      const response = await route.fetch();
      const body = await response.json();
      body.display_image.sha256 = "0".repeat(64);
      await route.fulfill({ response, json: body });
    });
    await page
      .getByRole("link", { name: "Open visual report", exact: true })
      .click();
    await expect(
      page.getByText("Report image checksum mismatch.", { exact: true }),
    ).toBeVisible();
    await expect(page.locator(".reader-photo img")).toHaveCount(0);
    await page.unroute("**/api/v1/reports/*/document");
    await page.getByRole("button", { name: "Retry connection" }).click();
    await expect(
      page.getByRole("heading", {
        name: "Unclear",
        level: 1,
      }),
    ).toBeVisible();
    await page.reload();
    await expect(
      page.getByRole("heading", { name: "Report unavailable" }),
    ).toBeVisible();
    await expect(
      page.getByRole("link", { name: "Open workspace", exact: true }),
    ).toBeVisible();
  } finally {
    if (receipt)
      await page.request.delete(`/api/v1/evidence/${receipt.evidence_id}`, {
        headers: { Authorization: `Bearer ${receipt.access_token}` },
      });
  }
});
