import { expect, test } from "@playwright/test";

// A 1x1 PNG generated expressly for transport/decoder QA; no scene-origin label or model claim.
const png = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=", "base64");
test("real upload → worker → partial findings → JSON → delete", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Select an image").setInputFiles({ name: "qa.png", mimeType: "image/png", buffer: png });
  await page.getByRole("button", { name: "Upload and inspect" }).click();
  await expect(page.getByRole("heading", { name: "Intake receipt" })).toBeVisible();
  await expect(page.locator(".row strong")).toHaveText(/^(COMPLETED|PARTIAL)$/, { timeout: 30000 });
  await expect(page.locator("p").filter({ hasText: "Stored bytes match the digest recorded at upload." })).toBeVisible();
  if (process.env.EXPECT_CF224 === "1") {
    await expect(page.getByRole("heading", { name: "CF-224 / Experimental signal" })).toBeVisible();
  } else {
    await expect(page.getByText("MODEL_NOT_QUALIFIED")).toBeVisible();
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy();
  await page.screenshot({ path: `../../docs/implementation_reports/screenshots/quick-check-${test.info().project.name}.png`, fullPage: true });
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download analysis JSON" }).click();
  expect((await download).suggestedFilename()).toBe("analysis.json");
  await expect(page.getByRole("status").filter({ hasText: "Export SHA-256 verified:" })).toBeVisible();
  await page.getByRole("button", { name: "Generate readable report" }).click();
  await expect(page.getByRole("button", { name: "Download readable PDF" })).toBeVisible({ timeout: 30000 });
  const pdfDownload = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download readable PDF" }).click();
  expect((await pdfDownload).suggestedFilename()).toBe("originscope-report.pdf");
  await page.getByRole("button", { name: "Delete evidence" }).click();
  await expect(page.getByText("Evidence and analysis access deleted.")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Intake receipt" })).toHaveCount(0);
});
