import { defineConfig } from "@playwright/test";

/** Screenshot survey for design review. Writes only to the ignored .data directory. */
export default defineConfig({
  testDir: "./visual",
  timeout: 360000,
  fullyParallel: false,
  workers: 1,
  use: { baseURL: "http://127.0.0.1:3000" },
});
