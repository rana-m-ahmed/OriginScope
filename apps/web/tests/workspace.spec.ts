import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { execFileSync } from "node:child_process";
import path from "node:path";
import fs from "node:fs";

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

test("private case → note revision → verdict report → benchmark → reload recovery", async ({
  page,
  request,
}, info) => {
  test.setTimeout(150000);
  const owner = JSON.parse(
    execFileSync(
      python,
      [
        "-c",
        "import json; from services.api.app.config import Settings; from services.api.app.database import Database; from services.api.app.owners import create_owner; info,key=create_owner(Database(Settings().data_dir),'Disposable browser workspace QA'); print(json.dumps({'owner_id':info.owner_id,'token':key}))",
      ],
      { cwd: root, encoding: "utf8" },
    ),
  );
  const headers = { Authorization: `Bearer ${owner.token}` };
  const title = `Browser case ${info.project.name} ${Date.now()}`;
  const datasetName = `Browser runtime QA ${info.project.name}`;
  let caseId = "";
  try {
    await page.goto("/workspace");
    await page.getByLabel("Workspace key").fill(owner.token);
    await page
      .getByRole("button", { name: "Open workspace", exact: true })
      .click();
    await expect(
      page.getByRole("heading", { name: "Disposable browser workspace QA" }),
    ).toBeVisible();
    await page.getByLabel("New case title").fill(title);
    await page
      .getByRole("button", { name: "Create case", exact: true })
      .click();
    const selectedCase = page.getByRole("region", { name: "Selected case" });
    await expect(
      selectedCase.getByRole("heading", { name: title, exact: true }),
    ).toBeVisible();
    caseId = new URL(page.url()).searchParams.get("case") || "";
    expect(caseId).toBeTruthy();
    await page.getByLabel("Case image", { exact: true }).setInputFiles({
      name: "owned-qa.png",
      mimeType: "image/png",
      buffer: png,
    });
    await page
      .getByLabel("I authorize this private case", { exact: false })
      .check();
    await page
      .getByRole("button", { name: "Upload and retain in case" })
      .click();
    await expect(
      selectedCase.getByText("Image attached with explicit retention."),
    ).toBeVisible();
    await selectedCase
      .getByRole("button", { name: "Show preview", exact: true })
      .click();
    await expect(
      selectedCase.getByAltText("Sanitized preview of case evidence"),
    ).toBeVisible();
    const originalDownload = page.waitForEvent("download");
    await selectedCase
      .getByRole("button", { name: "Download verified original", exact: true })
      .click();
    expect((await originalDownload).suggestedFilename()).toBe("original-image");
    await expect(
      selectedCase
        .getByRole("status")
        .filter({ hasText: "Original downloaded and verified." }),
    ).toBeVisible();
    await selectedCase
      .getByText("Change this image's case retention", { exact: true })
      .click();
    await selectedCase
      .getByLabel("New case retention days", { exact: true })
      .fill("2");
    await selectedCase
      .getByLabel("I authorize the new retention period for this image.", {
        exact: true,
      })
      .check();
    await selectedCase
      .getByRole("button", { name: "Update case retention", exact: true })
      .click();
    await expect(
      selectedCase.getByText("Case retention updated.", { exact: true }),
    ).toBeVisible();
    await selectedCase
      .getByRole("button", { name: "Notes", exact: true })
      .click();
    await page
      .getByLabel("Reviewer note", { exact: true })
      .fill("Initial hypothesis — unverified.");
    await page.getByRole("button", { name: "Add note", exact: true }).click();
    await expect(
      selectedCase
        .locator("p")
        .filter({ hasText: /^Initial hypothesis — unverified\.$/ }),
    ).toBeVisible();
    await selectedCase
      .getByText("Revise note or read history", { exact: true })
      .click();
    await page
      .getByLabel("Revised reviewer note", { exact: true })
      .fill("Revised human hypothesis — unverified.");
    await page
      .getByRole("button", { name: "Save note revision", exact: true })
      .click();
    await expect(selectedCase.getByText("Note revision saved.")).toBeVisible();
    await page
      .getByRole("button", { name: "Read revision history", exact: true })
      .click();
    await expect(
      selectedCase.getByText("Revision 1: Initial hypothesis — unverified."),
    ).toBeVisible();
    await selectedCase
      .getByRole("button", { name: "Images", exact: true })
      .click();
    await page
      .getByRole("button", { name: "Analyze image", exact: true })
      .click();
    const analysis = page.getByRole("region", { name: "Case analysis" });
    await expect(
      analysis.getByRole("status").filter({ hasText: /^(Complete|Partially complete)$/ }),
    ).toBeVisible({ timeout: 60000 });
    await expect(
      analysis.getByRole("heading", { name: "Unclear" }),
    ).toBeVisible();
    await expect(analysis.getByAltText("Sanitized preview of the image in the selected analysis")).toBeVisible();
    await analysis.getByLabel("Include this case", { exact: false }).check();
    await analysis
      .getByRole("button", { name: "Generate report", exact: true })
      .click();
    await expect(
      analysis.getByRole("button", {
        name: "Download PDF",
        exact: true,
      }),
    ).toBeVisible({ timeout: 45000 });
    const download = page.waitForEvent("download");
    await analysis
      .getByRole("button", { name: "Download PDF", exact: true })
      .click();
    const folder = path.join(root, ".data", "browser-workspace-qa");
    fs.mkdirSync(folder, { recursive: true });
    const pdf = path.join(folder, `${info.project.name}.pdf`);
    await (await download).saveAs(pdf);
    const text = execFileSync(
      python,
      [
        "-c",
        "import sys; from pypdf import PdfReader; r = PdfReader(sys.argv[1]); assert 2 <= len(r.pages) <= 5; print(' '.join(p.extract_text() for p in r.pages))",
        pdf,
      ],
      { encoding: "utf8" },
    );
    expect(text).toContain("Evidence in favour");
    expect(text).toContain("Evidence against");
    expect(text).toContain("Revised human hypothesis");
    const returnToCase = page.url();
    await page.getByRole("link", { name: "Open visual report", exact: true }).click();
    await expect(page.getByRole("heading", { level: 1, name: "Unclear" })).toBeVisible();
    await expect(page.locator(".reader-notes")).toContainText("Revised human hypothesis");
    await page.reload();
    await expect(page.locator(".reader-notes")).toContainText("Revised human hypothesis");
    await page.getByRole("link", { name: "Back to case", exact: true }).click();
    await expect(page).toHaveURL(returnToCase);
    await page
      .getByRole("link", { name: "Benchmark Lab", exact: true })
      .click();
    await page.getByLabel("Open a case").selectOption(caseId);
    const lab = page.getByRole("region", {
      name: "Benchmark Lab",
      exact: true,
    });
    await lab
      .getByText("Register images from the selected case", { exact: true })
      .click();
    await lab.getByLabel("Dataset name", { exact: true }).fill(datasetName);
    await lab
      .getByLabel("Source / collection description")
      .fill("Owned procedural browser fixture");
    await lab
      .getByLabel("Rights / license record")
      .fill("Self-created QA; no third-party source");
    await lab
      .getByLabel("I declare private-use rights", { exact: false })
      .check();
    await lab
      .getByRole("button", {
        name: "Register case performance dataset",
        exact: true,
      })
      .click();
    await expect(
      lab.getByText("READY_DEVELOPMENT_ONLY", { exact: true }),
    ).toBeVisible();
    await lab
      .getByRole("button", { name: "Queue benchmark run", exact: true })
      .click();
    if (process.env.EXPECT_CF224 === "1") {
      const run = lab.getByRole("region", {
        name: "Benchmark run",
        exact: true,
      });
      await expect(run.getByRole("status")).toHaveText("COMPLETED", {
        timeout: 60000,
      });
      const exported = page.waitForEvent("download");
      await run
        .getByRole("button", { name: "Download benchmark export" })
        .click();
      expect((await exported).suggestedFilename()).toBe("benchmark.json");
      await expect(run.getByRole("status")).toContainText(
        "Benchmark SHA-256 verified",
      );
    } else {
      await expect(
        lab.getByText("A locally qualified checkpoint is required for the selected model.", {
          exact: false,
        }),
      ).toBeVisible();
    }
    expect(
      (
        await new AxeBuilder({ page })
          .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
          .analyze()
      ).violations,
    ).toEqual([]);
    expect(
      await page.evaluate(() => ({
        local: localStorage.length,
        session: sessionStorage.length,
      })),
    ).toEqual({ local: 0, session: 0 });
    await page.goto(`/workspace?case=${caseId}`);
    await page.reload();
    await expect(
      page.getByRole("heading", {
        name: "Disposable browser workspace QA",
        exact: true,
      }),
    ).toBeVisible();
    await expect(page.getByLabel("Workspace key")).toHaveCount(0);
    await selectedCase
      .getByRole("button", { name: "Notes", exact: true })
      .click();
    await expect(
      page
        .locator("p")
        .filter({ hasText: /^Revised human hypothesis — unverified\.$/ }),
    ).toBeVisible();
    await selectedCase
      .getByRole("button", { name: "History", exact: true })
      .click();
    await page
      .getByRole("button", { name: "Load history", exact: true })
      .click();
    await expect(
      page.getByRole("button", { name: "Download saved PDF", exact: true }),
    ).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    await page.screenshot({
      path: path.join(folder, `workspace-${info.project.name}.png`),
      fullPage: true,
    });
    await page
      .getByRole("button", { name: "Lock workspace", exact: true })
      .click();
    await expect(page.getByLabel("Workspace key")).toHaveValue("");
    await expect(
      page.getByRole("region", { name: "Selected case" }),
    ).toHaveCount(0);
  } finally {
    try {
      const datasets = await request.get(
        "/api/v1/benchmarks/datasets",
        { headers },
      );
      for (const value of await datasets.json())
        await request.delete(
          `/api/v1/benchmarks/datasets/${value.dataset_id}`,
          { headers },
        );
      const cases = await request.get("/api/v1/cases", {
        headers,
      });
      for (const value of await cases.json()) {
        const detail = await (
          await request.get(`/api/v1/cases/${value.case_id}`, {
            headers,
          })
        ).json();
        for (const image of detail.evidence)
          await request.delete(
            `/api/v1/evidence/${image.evidence_id}`,
            { headers },
          );
        await request.delete(
          `/api/v1/cases/${value.case_id}`,
          { headers },
        );
      }
    } finally {
      execFileSync(python, ["-m", "scripts.revoke_owner", owner.owner_id], {
        cwd: root,
        stdio: "pipe",
      });
    }
  }
});
