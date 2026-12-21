#!/usr/bin/env node

const { execSync, execFileSync } = require('child_process');
const { existsSync } = require('fs');
const { join } = require('path');

const analyzerPath = join(__dirname, '..', 'analyzer.py');
const args = process.argv.slice(2).join(' ');

function hasPython() {
  for (const cmd of ['python3', 'python']) {
    try {
      execFileSync(cmd, ['--version'], { stdio: 'pipe' });
      return cmd;
    } catch {}
  }
  return null;
}

function hasPyyaml(python) {
  try {
    execFileSync(python, ['-c', 'import yaml'], { stdio: 'pipe' });
    return true;
  } catch {
    return false;
  }
}

const python = hasPython();
if (!python) {
  console.error('Error: Python 3 is required. Install from https://python.org');
  process.exit(1);
}

if (!hasPyyaml(python)) {
  console.error('Installing pyyaml...');
  try {
    execSync(`${python} -m pip install pyyaml -q`, { stdio: 'inherit' });
  } catch {
    console.error('Error: Could not install pyyaml. Run: pip install pyyaml');
    process.exit(1);
  }
}

try {
  const result = execSync(`${python} -I "${analyzerPath}" ${args}`, {
    stdio: 'inherit',
    cwd: process.cwd(),
  });
  process.exit(0);
} catch (e) {
  process.exit(e.status || 1);
}
