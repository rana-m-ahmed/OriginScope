import { expect, test } from "@playwright/test";
import { execFileSync } from "node:child_process";
import path from "node:path";
import fs from "node:fs";
import AxeBuilder from "@axe-core/playwright";

const root = path.resolve(__dirname, "../../..");
const localPython = path.join(
  root,
  ".venv",
  process.platform === "win32" ? "Scripts/python.exe" : "bin/python",
);
const python = fs.existsSync(localPython) ? localPython : "python";
const png = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
  "base64",
);

test("save a temporary inspection, restore after reload and lock every open tab", async ({
  page,
  context,
  request,
}, info) => {
  test.setTimeout(90000);
  const owner = JSON.parse(
    execFileSync(
      python,
      [
        "-c",
        "import json; from services.api.app.config import Settings; from services.api.app.database import Database; from services.api.app.owners import create_owner; info,key=create_owner(Database(Settings().data_dir),'Returning user QA'); print(json.dumps({'owner_id':info.owner_id,'token':key}))",
      ],
      { cwd: root, encoding: "utf8" },
    ),
  );
  const headers = { Authorization: `Bearer ${owner.token}` };
  let evidence: { evidence_id: string; access_token: string } | null = null;
  let caseId = "";
  try {
    await page.goto("/workspace");
    await page.getByLabel("Workspace key").fill(owner.token);
    await page
      .getByRole("button", { name: "Open workspace", exact: true })
      .click();
    await expect(
      page.getByRole("heading", { name: "Returning user QA" }),
    ).toBeVisible();
    await page.getByRole("link", { name: "Inspect", exact: true }).click();
    await page
      .getByLabel("Select an image")
      .setInputFiles({ name: "keep.png", mimeType: "image/png", buffer: png });
    const upload = page.waitForResponse(
      (response) =>
        response.url().endsWith("/api/v1/evidence") &&
        response.request().method() === "POST",
    );
    await page.getByRole("button", { name: "Upload and inspect" }).click();
    evidence = await (await upload).json();
    await page.getByLabel("New case name").fill("Keep this investigation");
    await page
      .getByLabel(
        "I authorize this case to retain the image for this period.",
        { exact: true },
      )
      .check();
    let lostAttachment = false;
    let attachmentKey = "";
    await page.route("**/api/v1/cases/*/evidence", async route => {
      if (route.request().method() !== "POST") return route.continue();
      const key = route.request().headers()["idempotency-key"];
      if (!lostAttachment) {
        attachmentKey = key;
        const response = await route.fetch();
        expect(response.status()).toBe(200);
        lostAttachment = true;
        await route.abort();
      } else {
        expect(key).toBe(attachmentKey);
        await route.continue();
      }
    });
    await page.getByRole("button", { name: "Save image to case" }).click();
    await expect(page.getByRole("alert").filter({ hasText: /failed|completed|connection|fetch/i })).toBeVisible();
    await page.getByRole("button", { name: "Save image to case" }).click();
    const caseLink = page.getByRole("link", { name: "Open case", exact: true });
    await expect(caseLink).toBeVisible();
    caseId =
      new URL(
        (await caseLink.getAttribute("href"))!,
        page.url(),
      ).searchParams.get("case") || "";
    expect(caseId).toBeTruthy();
    await caseLink.click();
    await expect(page).toHaveURL(new RegExp(`/workspace\\?case=${caseId}`));
    await page.reload();
    await expect(
      page.getByRole("heading", {
        name: "Keep this investigation",
        exact: true,
      }),
    ).toBeVisible();
    await expect(page.getByLabel("Workspace key")).toHaveCount(0);
    if (info.project.use.viewport!.width <= 900) {
      const chooser = page.getByRole("button", {
        name: "Choose or create a case",
      });
      await expect(chooser).toHaveAttribute("aria-expanded", "false");
      await expect(page.getByLabel("Search cases")).toBeHidden();
      await chooser.click();
      await expect(page.getByLabel("Search cases")).toBeVisible();
      await chooser.click();
      await expect(page.getByLabel("Search cases")).toBeHidden();
    }
    const selected = page.getByRole("region", {
      name: "Selected case",
      exact: true,
    });
    await selected.getByRole("button", { name: "Notes", exact: true }).click();
    await page
      .getByLabel("Reviewer note", { exact: true })
      .fill("Draft survives switching tasks");
    await selected.getByRole("button", { name: "Images", exact: true }).click();
    await selected.getByRole("button", { name: "Notes", exact: true }).click();
    await expect(page.getByLabel("Reviewer note", { exact: true })).toHaveValue(
      "Draft survives switching tasks",
    );
    expect(
      (
        await new AxeBuilder({ page })
          .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
          .analyze()
      ).violations,
    ).toEqual([]);
    const cookies = await context.cookies();
    const session = cookies.find(
      (cookie) => cookie.name === "originscope_session",
    );
    expect(session?.httpOnly).toBeTruthy();
    expect(session?.sameSite).toBe("Strict");
    expect(JSON.stringify(cookies)).not.toContain(owner.token);
    expect(
      await page.evaluate(() => [localStorage.length, sessionStorage.length]),
    ).toEqual([0, 0]);
    await page.screenshot({
      path: `../../.data/frontend-experience/cases-${info.project.name}.png`,
      fullPage: true,
    });
    const other = await context.newPage();
    await other.goto(`/workspace?case=${caseId}`);
    await expect(
      other.getByRole("heading", {
        name: "Keep this investigation",
        exact: true,
      }),
    ).toBeVisible();
    await page
      .getByRole("button", { name: "Lock workspace", exact: true })
      .click();
    await expect(page.getByLabel("Workspace key")).toBeVisible();
    await expect(other.getByLabel("Workspace key")).toBeVisible();
    await expect(
      other.getByRole("region", { name: "Selected case" }),
    ).toHaveCount(0);
    await other.close();
  } finally {
    if (evidence)
      await request.delete(
        `/api/v1/evidence/${evidence.evidence_id}`,
        { headers: { Authorization: `Bearer ${evidence.access_token}` } },
      );
    if (caseId)
      await request.delete(`/api/v1/cases/${caseId}`, {
        headers,
      });
    execFileSync(python, ["-m", "scripts.revoke_owner", owner.owner_id], {
      cwd: root,
      stdio: "pipe",
    });
  }
});
