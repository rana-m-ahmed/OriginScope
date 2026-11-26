import { expect, test } from "@playwright/test";

const png =
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=";

test("drop rejects invalid selections and ignores replacement while uploading", async ({
  page,
}) => {
  test.setTimeout(90000);
  await page.goto("/analyze");
  const chooserEvent = page.waitForEvent("filechooser");
  await page.locator(".upload-dropzone").click();
  await (await chooserEvent).setFiles({ name: "chosen.png", mimeType: "image/png", buffer: Buffer.from(png, "base64") });
  await expect(page.locator(".selected-file")).toContainText("chosen.png");

  async function drop(
    files: { name: string; type: string; bytes?: string; size?: number }[],
  ) {
    const transfer = await page.evaluateHandle((items) => {
      const data = new DataTransfer();
      for (const item of items) {
        const bytes = item.bytes
          ? Uint8Array.from(atob(item.bytes), (c) => c.charCodeAt(0))
          : new Uint8Array(item.size ?? 6);
        data.items.add(new File([bytes], item.name, { type: item.type }));
      }
      return data;
    }, files);
    await page
      .locator(".upload-dropzone")
      .dispatchEvent("drop", { dataTransfer: transfer });
    await transfer.dispose();
  }
  await drop([{ name: "bad.gif", type: "image/gif" }]);
  await expect(
    page.getByRole("status").filter({ hasText: "Choose a JPEG" }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Upload and inspect" }),
  ).toBeDisabled();
  await drop([
    { name: "large.png", type: "image/png", size: 20 * 1024 * 1024 + 1 },
  ]);
  await expect(
    page.getByText("Choose an image no larger than 20 MiB."),
  ).toBeVisible();
  await drop([
    { name: "one.png", type: "image/png", bytes: png },
    { name: "two.png", type: "image/png", bytes: png },
  ]);
  await expect(page.getByText("Choose one image at a time.")).toBeVisible();
  await drop([{ name: "dropped.png", type: "image/png", bytes: png }]);
  await expect(page.locator(".selected-file")).toContainText("dropped.png");
  expect(
    await page
      .getByLabel("Select an image")
      .evaluate((input: HTMLInputElement) => input.files?.[0].name),
  ).toBe("dropped.png");
  let release!: () => void;
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/api/v1/evidence", async (route) => {
    if (route.request().method() === "POST") await held;
    await route.continue();
  });
  try {
    await page.getByRole("button", { name: "Upload and inspect" }).click();
    await expect(
      page.getByRole("button", { name: "Uploading and validating..." }),
    ).toBeDisabled();
    await drop([{ name: "replacement.png", type: "image/png", bytes: png }]);
    await expect(page.locator(".selected-file")).toContainText("dropped.png");
  } finally {
    release();
  }
  await expect(
    page.getByRole("heading", { name: "Your image", exact: true }),
  ).toBeVisible();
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
