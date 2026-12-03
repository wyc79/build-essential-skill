// The catalogue check: every .js file is named in its nearest catalogue, and every path a catalogue names exists.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SKIP = new Set(['node_modules', '.git']);
const posix = (p) => p.split(sep).join('/');

function walk(dir, keep) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    if (SKIP.has(e.name)) return [];
    const p = join(dir, e.name);
    return e.isDirectory() ? walk(p, keep) : keep(e.name) ? [p] : [];
  });
}

function nearestCatalogue(file) {
  for (let d = dirname(file); ; d = dirname(d)) {
    if (existsSync(join(d, 'AGENTS.md'))) return d;
    if (d === ROOT) return null;
  }
}

test('every source and test file is named in its catalogue', () => {
  const unlisted = [];
  for (const file of walk(ROOT, (n) => n.endsWith('.js'))) {
    const dir = nearestCatalogue(file);
    const text = readFileSync(join(dir, 'AGENTS.md'), 'utf8');
    if (!text.includes('`' + posix(relative(dir, file)) + '`')) unlisted.push(posix(relative(ROOT, file)));
  }
  assert.deepEqual(unlisted, []);
});

test('every path a catalogue names exists, and each catalogue has a CLAUDE.md import', () => {
  const problems = [];
  for (const cat of walk(ROOT, (n) => n === 'AGENTS.md')) {
    const dir = dirname(cat);
    if (!existsSync(join(dir, 'CLAUDE.md')) || !readFileSync(join(dir, 'CLAUDE.md'), 'utf8').includes('@AGENTS.md')) {
      problems.push(`${posix(relative(ROOT, dir)) || '.'}: no CLAUDE.md import`);
    }
    for (const [, token] of readFileSync(cat, 'utf8').matchAll(/`([^`\s]+)`/g)) {
      if (!/\/|\.(js|md|json)$/.test(token) || /[*?<>]/.test(token)) continue;
      if (!existsSync(join(dir, token)) && !existsSync(join(ROOT, token))) problems.push(`${posix(relative(ROOT, cat))}: ${token}`);
    }
  }
  assert.deepEqual(problems, []);
});
