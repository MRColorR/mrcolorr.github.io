import { defineConfig, devices } from "@playwright/test";
import { site } from "./site.mjs";

const baseURL = new URL(site.baseURL);
if (!["localhost", "127.0.0.1", "[::1]"].includes(baseURL.hostname)) {
  throw new Error("Frontend quality tests must use an isolated loopback server");
}

export default defineConfig({
  testDir: ".",
  testMatch: "frontend.spec.mjs",
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: 0,
  workers: process.env.CI ? 2 : undefined,
  reporter: [["list"], ["html", { open: "never" }]],
  updateSnapshots: "none",
  snapshotPathTemplate: "{testDir}/baselines/{projectName}/{arg}{ext}",
  use: {
    ...devices["Desktop Chrome"],
    baseURL: site.baseURL,
    reducedMotion: "reduce",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { browserName: "chromium" } }],
  webServer: {
    command: site.serverCommand,
    url: site.baseURL,
    reuseExistingServer: false,
    timeout: 60_000,
  },
});
