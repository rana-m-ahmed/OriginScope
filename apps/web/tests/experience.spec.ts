import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const png = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
  "base64",
);

test("keyboard navigation, help, invalid input and missing page recovery", async ({
  page,
}, info) => {
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Skip to content" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await page.getByRole("link", { name: "Inspect", exact: true }).click();
  await page.getByLabel("Select an image").setInputFiles({
    name: "unsupported.gif",
    mimeType: "image/gif",
    buffer: Buffer.from("GIF89a"),
  });
  await expect(
    page.getByRole("button", { name: "Upload and inspect" }),
  ).toBeDisabled();
  await expect(
    page.getByText("Choose a JPEG, PNG or still WebP image.", { exact: true }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Guide", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Privacy, access and retention" }),
  ).toBeVisible();
  expect(
    (
      await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page.goto("/missing-page");
  await expect(
    page.getByRole("heading", { name: "This page could not be found." }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Open workspace", exact: true }).click();
  await expect(page.getByLabel("Workspace key")).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Open workspace", exact: true }),
  ).toBeDisabled();
  await page.screenshot({
    path: `../../.data/frontend-experience/unlock-${info.project.name}.png`,
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
});

test("a committed upload with a lost response retries the same intent", async ({
  page,
}) => {
  test.setTimeout(90000);
  let firstId = "";
  let requests = 0;
  const keys: string[] = [];
  await page.route("**/api/v1/evidence", async (route) => {
    if (route.request().method() !== "POST") {
      await route.continue();
      return;
    }
    requests++;
    keys.push(route.request().headers()["idempotency-key"]);
    if (requests === 1) {
      const result = await route.fetch();
      expect(result.status()).toBe(201);
      firstId = (await result.json()).evidence_id;
      await route.abort("failed");
    } else {
      const result = await route.fetch();
      expect((await result.json()).evidence_id).toBe(firstId);
      await route.fulfill({ response: result });
    }
  });
  await page.goto("/analyze");
  await page
    .getByLabel("Select an image")
    .setInputFiles({ name: "retry.png", mimeType: "image/png", buffer: png });
  await page.getByRole("button", { name: "Upload and inspect" }).click();
  await expect(
    page.getByText("You can retry here with the same image.", { exact: false }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Guide", exact: true }).click();
  await page.getByRole("link", { name: "Inspect", exact: true }).click();
  await expect(page.getByText("retry.png", { exact: false })).toBeVisible();
  await page.getByRole("button", { name: "Upload and inspect" }).click();
  await expect(
    page.getByRole("heading", { name: "Your image", exact: true }),
  ).toBeVisible();
  expect(requests).toBe(2);
  expect(keys[0]).toBe(keys[1]);
  await page
    .getByRole("button", { name: "Delete evidence", exact: true })
    .click();
  await page
    .getByRole("dialog")
    .getByRole("button", { name: "Delete evidence", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Your image", exact: true }),
  ).toHaveCount(0);
});
