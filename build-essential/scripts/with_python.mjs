#!/usr/bin/env node
// Run a Python script with the first Python 3.9+ that actually runs, for projects whose
// commands run under Node (an npm script: "check": "node tools/with_python.mjs tools/check_catalogues.py").
//   node with_python.mjs script.py [args...]
//   node with_python.mjs --which        print the command it would use
//   node with_python.mjs --candidates   print what it tries, in order
// Same order as with_python.sh: $PYTHON, python3, python, py -3, then ~/miniconda3, ~/anaconda3
// and %LOCALAPPDATA%\Programs\Python\Python3*. A candidate counts only if it runs: on Windows,
// python and python3 can be the Microsoft Store alias, which prints "Python was not found..."
// and exits 49 (measured 2026-12-06), so finding a name on PATH proves nothing.
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

const PROBE = "import sys; sys.exit(sys.version_info < (3, 9))";

function candidates() {
  const out = [];
  if (process.env.PYTHON) out.push([process.env.PYTHON]);
  out.push(["python3"], ["python"], ["py", "-3"]);
  const home = process.env.HOME || homedir();
  for (const base of ["miniconda3", "anaconda3"]) {
    out.push([join(home, base, "python.exe")], [join(home, base, "bin", "python3")]);
  }
  const dir = join(process.env.LOCALAPPDATA || join(home, "AppData", "Local"), "Programs", "Python");
  if (existsSync(dir)) {
    for (const d of readdirSync(dir).filter((d) => d.startsWith("Python3")).sort()) {
      out.push([join(dir, d, "python.exe")]);
    }
  }
  return out;
}

const works = (cmd) => {
  const r = spawnSync(cmd[0], [...cmd.slice(1), "-c", PROBE], { stdio: "ignore" });
  return !r.error && r.status === 0;
};

const args = process.argv.slice(2);
if (args[0] === "--candidates") {
  for (const c of candidates()) console.log(c.join(" "));
  process.exit(0);
}
const found = candidates().find(works);
if (!found) {
  console.error("with_python: no Python 3.9+ that runs. Tried $PYTHON, python3, python, py -3, ~/miniconda3, " +
    "~/anaconda3 and %LOCALAPPDATA%\\Programs\\Python\\Python3*. Set PYTHON to the interpreter's full path.");
  process.exit(127);
}
if (args[0] === "--which") {
  console.log(found.join(" "));
  process.exit(0);
}
const r = spawnSync(found[0], [...found.slice(1), ...args], { stdio: "inherit" });
process.exit(r.status ?? 1);
