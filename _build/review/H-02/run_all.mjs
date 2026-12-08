// Runs every H-02 repro (H2-*.mjs with node, H2-*.py with python) and prints one line each, then a count.
// From the repo root:  H02_DEPS=/tmp/h02deps TZ=America/Los_Angeles node _build/review/H-02/run_all.mjs
// A repro exits 1 while its bug is there; "fixed" means it now exits 0.
import fs from 'fs';
import path from 'path';
import { spawnSync } from 'child_process';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const py = spawnSync('python3', ['--version']).status === 0 ? 'python3' : 'python';
const files = fs.readdirSync(here).filter((f) => /^H2-\d+-.*\.(mjs|py)$/.test(f)).sort();
let open = 0, fixed = 0, broken = 0;
for (const f of files) {
  const cmd = f.endsWith('.py') ? py : process.execPath;
  const r = spawnSync(cmd, [path.join(here, f)], { encoding: 'utf8', timeout: 300000, env: process.env });
  const line = ((r.stdout || '') + (r.stderr || '')).trim().split('\n').pop();
  const state = r.status === 1 ? 'OPEN ' : r.status === 0 ? 'FIXED' : 'ERROR';
  if (r.status === 1) open++; else if (r.status === 0) fixed++; else broken++;
  console.log(`${state} ${f.padEnd(28)} ${line}`);
}
console.log(`${files.length} repros: ${open} open, ${fixed} fixed, ${broken} could not run`);
