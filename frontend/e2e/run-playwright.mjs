import { readFileSync } from "node:fs";
import process from "node:process";
import { spawnSync } from "node:child_process";
import { fileURLToPath, URL } from "node:url";
import { dirname, resolve } from "node:path";

const frontendRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const repoRoot = resolve(frontendRoot, "..");
const backendRoot = resolve(repoRoot, "backend");

function readEnv(path) {
  const env = {};
  for (const line of readFileSync(path, "utf8").split(/\r?\n/)) {
    const match = /^\s*([A-Z_][A-Z0-9_]*)\s*=\s*(.*?)\s*$/.exec(line);
    if (match && !match[2].startsWith("#")) env[match[1]] = match[2].replace(/^(["'])(.*)\1$/, "$2");
  }
  return env;
}

const env = { ...readEnv(resolve(repoRoot, ".env")), ...process.env };
const target = env.TEST_DATABASE_URL;
if (!target) throw new Error("Set TEST_DATABASE_URL in the repository .env before running browser tests.");
const databaseName = new URL(target).pathname.replace(/^\//, "");
if (!databaseName.endsWith("_test")) {
  throw new Error(`Refusing to reset '${databaseName}'; the E2E target must end in _test.`);
}
for (const key of ["FOODFLOW_E2E_ADMIN_USERNAME", "FOODFLOW_E2E_ADMIN_PASSWORD",
  "FOODFLOW_E2E_STAFF_USERNAME", "FOODFLOW_E2E_STAFF_PASSWORD"]) {
  if (!env[key]) throw new Error(`Set ${key} for the isolated browser-test accounts.`);
}

const command = (program, args, options) => {
  const result = spawnSync(program, args, { stdio: "inherit", ...options });
  if (result.error) throw result.error;
  if (result.status !== 0) process.exit(result.status ?? 1);
};
const childEnv = { ...env, DATABASE_URL: target, TEST_DATABASE_URL: target, APP_ENV: "test" };
const playwrightCli = resolve(frontendRoot, "node_modules", "@playwright", "test", "cli.js");

function seedDemo(fixedNow) {
  command("uv", ["run", "alembic", "upgrade", "head"], {
    cwd: backendRoot,
    env: { ...childEnv, APP_FIXED_NOW: fixedNow },
  });
  command("uv", ["run", "python", "-m", "app.cli", "seed-demo", "--reset"], {
    cwd: backendRoot,
    env: { ...childEnv, APP_FIXED_NOW: fixedNow },
  });
}

function runPhase(phase, fixedNow, grep) {
  command(process.execPath, [playwrightCli, "test", "--grep", grep], {
    cwd: frontendRoot,
    env: { ...childEnv, APP_FIXED_NOW: fixedNow, E2E_PHASE: phase },
  });
}

const oct31 = "2026-10-31T10:00:00+08:00";
const nov1 = "2026-11-01T10:00:00+08:00";
const nov2 = "2026-11-02T10:00:00+08:00";

// One seeded state is carried across separately fixed backend clocks for TC-SM-01.
seedDemo(oct31);
runPhase("sm01-1031", oct31, "@sm01-1031");
runPhase("sm01-1101", nov1, "@sm01-1101");
runPhase("sm01-1102", nov2, "@sm01-1102");
runPhase("sm01-d1", nov2, "@sm01-d1");
runPhase("sm01-after-d1", nov2, "@sm01-after-d1");
command("uv", ["run", "python", "-m", "app.cli", "verify-stock"], {
  cwd: backendRoot,
  env: { ...childEnv, APP_FIXED_NOW: nov2 },
});

// TC-SM-02 uses an independent clean copy of the same deterministic demo seed.
seedDemo(oct31);
runPhase("sm02", oct31, "@sm02");
