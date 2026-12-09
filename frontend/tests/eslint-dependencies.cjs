const assert = require('node:assert/strict');
const { packages } = require('../package-lock.json');

const minimumVersions = {
  'brace-expansion': '1.1.21',
  'cross-spawn': '7.1.2',
};
const belowMinimum = [];

for (const [name, minimum] of Object.entries(minimumVersions)) {
  const major = minimum.split('.')[0];
  const entries = Object.entries(packages).filter(([path, { version }]) =>
    path.endsWith(`node_modules/${name}`) && version?.startsWith(`${major}.`),
  );
  assert.ok(entries.length, `${name} ${major}.x must appear in package-lock.json`);
  for (const [path, { version }] of entries) {
    if (!/^\d+\.\d+\.\d+$/.test(version) || version.localeCompare(minimum, 'en', { numeric: true }) < 0) {
      belowMinimum.push([path, version, minimum]);
    }
  }
}

assert.deepEqual(belowMinimum, [], 'ESLint dependencies must meet the patched minimum versions');
console.log('PASS patched ESLint dependencies');
