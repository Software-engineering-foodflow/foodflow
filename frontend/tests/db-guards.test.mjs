import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { delimiter, join, resolve } from "node:path";
import process from "node:process";
import test from "node:test";
import { URL, fileURLToPath } from "node:url";

const frontendRoot = resolve(fileURLToPath(new URL("..", import.meta.url)));
const repoRoot = resolve(frontendRoot, "..");
const runner = join(frontendRoot, "e2e", "run-playwright.mjs");
const demoScript = join(repoRoot, "scripts", "demo", "seed-demo.ps1");

function isolatedEnv(directory) {
  const marker = join(directory, "migration-was-invoked.txt");
  const uv = join(directory, "uv.cmd");
  writeFileSync(uv, '@echo off\r\necho invoked>%GUARD_MARKER%\r\nexit /b 0\r\n');
  return {
    marker,
    env: {
      ...process.env,
      GUARD_MARKER: marker,
      PATH: `${directory}${delimiter}${process.env.PATH ?? ""}`,
      TEST_DATABASE_URL: "postgresql://guard:guard@127.0.0.1/foodflow",
      FOODFLOW_E2E_ADMIN_USERNAME: "admin",
      FOODFLOW_E2E_ADMIN_PASSWORD: "admin-password",
      FOODFLOW_E2E_STAFF_USERNAME: "staff",
      FOODFLOW_E2E_STAFF_PASSWORD: "staff-password",
    },
  };
}

test("E2E runner rejects a non-_test database before migrations or reset", (t) => {
  const directory = mkdtempSync(join(tmpdir(), "foodflow-e2e-guard-"));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  const { env, marker } = isolatedEnv(directory);

  const result = spawnSync(process.execPath, [runner], { cwd: frontendRoot, env, encoding: "utf8" });

  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /must end in _test/);
  assert.throws(() => readFileSync(marker));
});

test("demo seed script rejects a non-_test database before migrations or reset", (t) => {
  if (process.platform !== "win32") {
    t.skip("The demo initializer is a PowerShell script and this regression check runs on Windows.");
    return;
  }

  const directory = mkdtempSync(join(tmpdir(), "foodflow-demo-guard-"));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  const { env, marker } = isolatedEnv(directory);

  const result = spawnSync("powershell.exe", [
    "-NoProfile",
    "-ExecutionPolicy",
    "Bypass",
    "-File",
    demoScript,
    "-Reset",
  ], { cwd: repoRoot, env, encoding: "utf8" });

  assert.ifError(result.error);
  assert.notEqual(result.status, 0);
  assert.match(`${result.stdout}\n${result.stderr}`, /must end in _test/);
  assert.throws(() => readFileSync(marker));
});
