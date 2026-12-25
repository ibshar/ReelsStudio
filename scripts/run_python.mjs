#!/usr/bin/env node
/** Cross-platform launcher for the project's .venv Python interpreter. */

import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const rootDir = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const venvPython =
  process.platform === "win32"
    ? join(rootDir, ".venv", "Scripts", "python.exe")
    : join(rootDir, ".venv", "bin", "python");

if (!existsSync(venvPython)) {
  console.error(
    `Virtual environment Python not found at: ${venvPython}\n` +
      `Create .venv and install requirements.txt first.`
  );
  process.exit(1);
}

const args = process.argv.slice(2);
const child = spawn(venvPython, args, {
  stdio: "inherit",
  shell: false,
});

child.on("error", (err) => {
  console.error(`Failed to start ${venvPython}: ${err.message}`);
  process.exit(1);
});

child.on("exit", (code, signal) => {
  if (signal) {
    process.kill(process.pid, signal);
    return;
  }
  process.exit(code ?? 1);
});
