import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests", timeout: 30000, fullyParallel: false,
  use: { baseURL: "http://127.0.0.1:3000", trace: "retain-on-failure" },
  projects: [360, 768, 1024, 1440].map(width => ({ name: `${width}px`, use: { viewport: { width, height: 1000 } } })),
});
