import { expect, test, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

/**
 * Captures every major screen at the design-review widths and records horizontal overflow and
 * console errors. Run against `python -m scripts.run_local` with SURVEY_LABEL=before|after.
 */
const root = path.resolve(__dirname, "../../..");
const label = process.env.SURVEY_LABEL ?? "survey";
const out = path.join(root, ".data", "ui-redesign", label);
const viewports = [[320, 800], [360, 800], [390, 844], [768, 1024], [1024, 768], [1280, 800], [1440, 900]];
const python = path.join(root, ".venv", process.platform === "win32" ? "Scripts/python.exe" : "bin/python");
const sample = JSON.parse(
  fs.readFileSync(path.join(root, "docs/implementation_reports/sample-consumer-report/report.json"), "utf8"),
);
const image = Buffer.from(sample.display_image.data, "base64");

type Row = { screen: string; width: number; overflow: number; errors: string[] };
const rows: Row[] = [];

async function shoot(page: Page, screen: string, errors: string[]) {
  for (const [width, height] of viewports) {
    await page.setViewportSize({ width, height });
    await page.waitForTimeout(150);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    await page.screenshot({ path: path.join(out, `${screen}-${width}.png`), fullPage: true });
    if ([320, 390, 1440].includes(width)) {
      await page.screenshot({ path: path.join(out, `${screen}-${width}-viewport.png`) });
    }
    rows.push({ screen, width, overflow, errors: [...errors] });
  }
  errors.length = 0;
}

test("survey all major screens", async ({ page }) => {
  fs.mkdirSync(out, { recursive: true });
  const errors: string[] = [];
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.emulateMedia({ reducedMotion: "reduce" });

  await page.goto("/");
  await shoot(page, "01-landing", errors);
  await page.getByRole("group", { name: "Evidence Plate perspectives" }).getByRole("button", { name: "History" }).click();
  await expect(page.locator("#plate-lens-description")).toContainText("Is there a signed record?");
  await shoot(page, "01-landing-history", errors);
  await page.getByRole("button", { name: "The details", exact: true }).click();
  await expect(page.locator(".measured-values li")).toHaveCount(5);
  await shoot(page, "01-landing-measurements", errors);
  await page.goto("/guide");
  await shoot(page, "02-guide", errors);
  await page.goto("/analyze");
  await expect(page.getByLabel("Select an image")).toBeAttached();
  await shoot(page, "03-inspect-empty", errors);

  await page.getByLabel("Select an image").setInputFiles({ name: "survey.jpg", mimeType: "image/jpeg", buffer: image });
  await page.getByRole("button", { name: "Upload and inspect" }).click();
  const analysis = page.getByRole("region", { name: "Analysis", exact: true });
  await expect(analysis.getByRole("status").first()).toHaveText(/^(Complete|Partially complete)$/, { timeout: 90000 });
  await shoot(page, "04-inspect-result", errors);
  await page.getByRole("button", { name: "Generate report" }).click();
  const open = page.getByRole("link", { name: "Open visual report", exact: true });
  await expect(open).toBeVisible({ timeout: 90000 });
  await shoot(page, "05-inspect-report-ready", errors);
  await open.click();
  await expect(page).toHaveURL(/\/reports\//);
  await page.waitForLoadState("networkidle");
  await shoot(page, "06-report-reader", errors);

  await page.goto("/workspace");
  await expect(page.getByLabel("Workspace key")).toBeVisible();
  await shoot(page, "07-workspace-locked", errors);
  const owner = JSON.parse(
    execFileSync(
      python,
      ["-c", "import json; from services.api.app.config import Settings; from services.api.app.database import Database; from services.api.app.owners import create_owner; info,key=create_owner(Database(Settings().data_dir),'Design survey workspace'); print(json.dumps({'token':key}))"],
      { cwd: root, encoding: "utf8" },
    ),
  );
  await page.getByLabel("Workspace key").fill(owner.token);
  await page.getByRole("button", { name: "Open workspace", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Design survey workspace" })).toBeVisible();
  await shoot(page, "08-workspace-empty", errors);
  await page.getByLabel("New case title").fill("Harbour photograph review");
  await page.getByRole("button", { name: "Create case", exact: true }).click();
  await expect(page.getByRole("region", { name: "Selected case" })).toBeVisible();
  await shoot(page, "09-workspace-case", errors);
  await page.getByLabel("Case image", { exact: true }).setInputFiles({ name: "survey-case.jpg", mimeType: "image/jpeg", buffer: image });
  await page.getByLabel("I authorize this private case", { exact: false }).check();
  await page.getByRole("button", { name: "Upload and retain in case" }).click();
  await expect(page.getByRole("button", { name: "Analyze image", exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Show preview", exact: true }).click();
  await expect(page.getByAltText("Sanitized preview of case evidence")).toBeVisible();
  await shoot(page, "09-workspace-image", errors);
  await page.getByRole("button", { name: "Analyze image", exact: true }).click();
  const caseAnalysis = page.getByRole("region", { name: "Case analysis" });
  await expect(caseAnalysis.getByRole("status").filter({ hasText: /^(Complete|Partially complete)$/ })).toBeVisible({ timeout: 90000 });
  await expect(caseAnalysis.getByAltText("Sanitized preview of the image in the selected analysis")).toBeVisible();
  await caseAnalysis.scrollIntoViewIfNeeded();
  await shoot(page, "09-workspace-analysis", errors);
  await page.getByRole("button", { name: "Notes", exact: true }).click();
  await page.getByLabel("Reviewer note", { exact: true }).fill("QA observation: illustrative test image.");
  await page.getByRole("button", { name: "Add note", exact: true }).click();
  await expect(page.getByText("QA observation: illustrative test image.", { exact: true })).toBeVisible();
  await shoot(page, "09-workspace-notes", errors);

  await page.goto("/benchmarks");
  await page.waitForLoadState("networkidle");
  await shoot(page, "10-benchmarks", errors);
  await page.goto("/missing-page");
  await shoot(page, "11-not-found", errors);

  fs.writeFileSync(path.join(out, "survey.json"), JSON.stringify(rows, null, 2));
  expect(rows.filter(row => row.overflow > 0)).toEqual([]);
});
