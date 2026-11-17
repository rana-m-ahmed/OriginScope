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
    "Understand the evidence",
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
  await analysis
    .getByText("Explore completed findings", { exact: true })
    .click();
  await expect(
    analysis.getByRole("heading", {
      name: "Original-file integrity",
      exact: true,
    }),
  ).toBeVisible();
  if (process.env.EXPECT_CF224 === "1")
    await expect(
      analysis.getByRole("heading", { name: "CF-224 statistical response" }),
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
  await page.getByRole("button", { name: "Generate readable report" }).click();
  await expect(
    page.getByRole("button", { name: "Download readable PDF" }),
  ).toBeVisible({ timeout: 45000 });
  const pdf = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download readable PDF" }).click();
  expect((await pdf).suggestedFilename()).toBe("originscope-report.pdf");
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
