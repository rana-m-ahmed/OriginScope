import { expect, test } from "@playwright/test";

test("temporary workspace creates and restores a case, then erases it on end", async ({
  page,
  context,
}) => {
  await page.goto("/workspace");
  await page.getByRole("button", { name: "Start a temporary workspace" }).click();
  await expect(
    page.getByRole("heading", { name: "Temporary workspace", exact: true }),
  ).toBeVisible();
  await page.getByText("Session details", { exact: true }).click();
  await expect(page.getByText(/temporary workspace and its saved data expire at/)).toBeVisible();

  const title = `Temporary case ${Date.now()}`;
  await page.getByLabel("New case title").fill(title);
  await page.getByRole("button", { name: "Create case", exact: true }).click();
  await expect(
    page.getByRole("region", { name: "Selected case" }).getByRole("heading", {
      name: title,
      exact: true,
    }),
  ).toBeVisible();

  const cookies = await context.cookies();
  const session = cookies.find((cookie) => cookie.name === "originscope_session");
  expect(session?.httpOnly).toBeTruthy();
  expect(session?.sameSite).toBe("Strict");
  expect(await page.evaluate(() => [localStorage.length, sessionStorage.length])).toEqual([0, 0]);

  await page.reload();
  await expect(
    page.getByRole("heading", { name: title, exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "End temporary workspace" }).click();
  await expect(
    page.getByRole("button", { name: "Start a temporary workspace" }),
  ).toBeVisible();
  expect(
    (await context.cookies()).some((cookie) => cookie.name === "originscope_session"),
  ).toBeFalsy();
});
