import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
const png = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
  "base64",
);
test("landing to inspection, readable findings, verified report and confirmed deletion", async ({
  page,
}, info) => {
  test.setTimeout(120000);
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "How was this image made?",
  );
  const landing = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
    .analyze();
  expect(landing.violations).toEqual([]);
  await page
    .getByRole("link", { name: "Inspect an image", exact: true })
    .click();
  await page
    .getByLabel("Select an image")
    .setInputFiles({ name: "qa.png", mimeType: "image/png", buffer: png });
  await page.getByRole("button", { name: "Upload and inspect" }).click();
  await expect(
    page.getByRole("heading", { name: "Your image", exact: true }),
  ).toBeVisible();
  const analysis = page.getByRole("region", { name: "Analysis", exact: true });
  await expect(analysis.getByRole("status")).toHaveText(
    /^(Complete|Partially complete)$/,
    { timeout: 45000 },
  );
  const registry = await (await page.request.get("/api/v1/models")).json();
  const primaryBlocked = registry.some(
    (m: { model_id: string; status: string }) =>
      m.model_id === "soko-786" && m.status === "BLOCKED_EXTERNAL_MODEL",
  );
  const secondaryBlocked = registry.some(
    (m: { model_id: string; status: string }) =>
      m.model_id === "dinov3l-lora" && m.status === "BLOCKED_EXTERNAL_MODEL",
  );
  if (primaryBlocked && secondaryBlocked) {
    await expect(analysis.getByRole("heading", { name: "Unclear", exact: true })).toBeVisible();
    await expect(analysis.getByText(/The AI detector did not run on this image/)).toBeVisible();
  }
  await analysis.getByRole("button", { name: "Inspect finding for File integrity", exact: true }).click();
  await expect(analysis.locator(".finding-card:focus")).toContainText("Original-file integrity");
  await expect(
    analysis.getByRole("heading", {
      name: "Original-file integrity",
      exact: true,
    }),
  ).toBeVisible();
  if (process.env.EXPECT_CF224 === "1")
    await expect(
      analysis.getByRole("heading", { name: "Soko-786 statistical response" }),
    ).toBeVisible();
  if (process.env.EXPECT_DINOV3 === "1")
    await expect(
      analysis.getByRole("heading", { name: "DINOv3-L LoRA statistical response" }),
    ).toBeVisible();
  await page.getByRole("link", { name: "Guide", exact: true }).click();
  await page.getByRole("link", { name: "Inspect", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Your image", exact: true }),
  ).toBeVisible();
  const inspection = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
    .analyze();
  expect(inspection.violations).toEqual([]);
  const downloaded = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download analysis JSON" }).click();
  expect((await downloaded).suggestedFilename()).toBe("analysis.json");
  await page.getByRole("button", { name: "Generate report" }).click();
  await expect(page.getByRole("button", { name: "Download PDF" })).toBeVisible({
    timeout: 45000,
  });
  const pdf = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download PDF" }).click();
  expect((await pdf).suggestedFilename()).toBe("originscope-report.pdf");
  const report = page.getByRole("region", { name: "Readable forensic report" });
  await expect(
    report.getByRole("button", { name: "Download report JSON" }),
  ).toBeHidden();
  await report.getByText("Technical exports", { exact: true }).click();
  await page.route("**/api/v1/reports/*/json", (route) =>
    route.fulfill({
      status: 200,
      body: "{}",
      headers: {
        "Content-Type": "application/json",
        "X-Artifact-SHA256": "0".repeat(64),
      },
    }),
  );
  await report.getByRole("button", { name: "Download report JSON" }).click();
  await expect(report.getByRole("status")).toHaveText(
    "Report checksum mismatch.",
  );
  await page.unroute("**/api/v1/reports/*/json");
  const json = page.waitForEvent("download");
  await report.getByRole("button", { name: "Download report JSON" }).click();
  expect((await json).suggestedFilename()).toBe("report.json");
  await expect(report.getByRole("status")).toHaveText(
    "Report downloaded and verified.",
  );
  await report.getByText("Verification details", { exact: true }).click();
  await expect(report.locator(".hash")).toHaveText(/^[a-f0-9]{64}$/);
  const bundle = page.waitForEvent("download");
  await report
    .getByRole("button", { name: "Download reviewer bundle" })
    .click();
  expect((await bundle).suggestedFilename()).toBe("reviewer-bundle.zip");
  await page.screenshot({
    path: `../../.data/frontend-experience/inspection-${info.project.name}.png`,
    fullPage: true,
  });
  await page
    .getByRole("button", { name: "Delete evidence", exact: true })
    .click();
  const dialog = page.getByRole("dialog", {
    name: "Delete this temporary evidence?",
  });
  await expect(dialog.getByRole("button", { name: "Keep it" })).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(
    page.getByRole("button", { name: "Delete evidence", exact: true }),
  ).toBeFocused();
  await page
    .getByRole("button", { name: "Delete evidence", exact: true })
    .click();
  await dialog
    .getByRole("button", { name: "Delete evidence", exact: true })
    .click();
  await expect(
    page.getByText("Temporary image access and analyses deleted.", {
      exact: false,
    }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
});
