import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig, devices } from "@playwright/test";

const configDir = dirname(fileURLToPath(import.meta.url));

function envFile(path: string): Record<string, string> {
  const result: Record<string, string> = {};
  try {
    for (const line of readFileSync(path, "utf8").split(/\r?\n/)) {
      const match = /^\s*([A-Z_][A-Z0-9_]*)\s*=\s*(.*?)\s*$/.exec(line);
      if (match && !match[2].startsWith("#")) result[match[1]] = match[2].replace(/^(["'])(.*)\1$/, "$2");
    }
  } catch { /* .env is optional when the values are provided in the shell. */ }
  return result;
}

const localEnv = envFile(resolve(configDir, "../.env"));
const testDatabaseUrl = process.env.TEST_DATABASE_URL ?? localEnv.TEST_DATABASE_URL;
if (!testDatabaseUrl) throw new Error("Playwright requires TEST_DATABASE_URL in .env or the environment.");
const databaseName = new URL(testDatabaseUrl).pathname.replace(/^\//, "");
if (!databaseName.endsWith("_test")) {
  throw new Error(`Playwright only runs against a database ending in _test; got '${databaseName}'.`);
}
const fixedNow = process.env.APP_FIXED_NOW ?? "2026-10-31T10:00:00+08:00";
const phase = process.env.E2E_PHASE ?? "manual";
const frontendPort = Number(process.env.E2E_FRONTEND_PORT ?? "5173");
if (!Number.isInteger(frontendPort) || frontendPort < 1 || frontendPort > 65535) {
  throw new Error("E2E_FRONTEND_PORT must be a valid TCP port.");
}
const frontendBaseUrl = `http://127.0.0.1:${frontendPort}`;
const slowMo = Number(process.env.E2E_SLOW_MO_MS ?? "0");
if (!Number.isFinite(slowMo) || slowMo < 0) throw new Error("E2E_SLOW_MO_MS must be a non-negative number.");
const apiCommand = process.env.E2E_PYTHON
  ? `"${process.env.E2E_PYTHON}" -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000`
  : "uv run uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000";
const dbEnv = { ...localEnv, ...process.env, DATABASE_URL: testDatabaseUrl, TEST_DATABASE_URL: testDatabaseUrl,
  APP_ENV: "test", APP_FIXED_NOW: fixedNow };

export default defineConfig({
  testDir: "./e2e",
  testMatch: "**/*.spec.ts",
  fullyParallel: false,
  workers: 1,
  reporter: [["list"], ["html", { outputFolder: `playwright-report/${phase}`, open: "never" }]],
  outputDir: `test-results/${phase}`,
  timeout: 60_000,
  expect: { timeout: 10_000 },
  use: {
    baseURL: frontendBaseUrl,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: process.env.E2E_RECORD_VIDEO === "false" ? "off" : "on",
    launchOptions: { slowMo },
    ...devices["Desktop Chrome"],
  },
  webServer: [
    {
      command: apiCommand,
      cwd: resolve(configDir, "../backend"),
      url: "http://127.0.0.1:8000/health",
      reuseExistingServer: false,
      timeout: 120_000,
      env: dbEnv,
    },
    {
      command: `npm run dev -- --host 127.0.0.1 --port ${frontendPort} --strictPort`,
      cwd: configDir,
      url: `${frontendBaseUrl}/health`,
      reuseExistingServer: false,
      timeout: 120_000,
      env: { ...process.env, BACKEND_URL: "http://127.0.0.1:8000" },
    },
  ],
});
