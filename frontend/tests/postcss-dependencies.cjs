const assert = require('node:assert/strict');
const { packages } = require('../package-lock.json');

const minimumVersions = {
  postcss: '8.5.34',
  nanoid: '3.3.20',
  'source-map-js': '1.2.4',
};
const belowMinimum = [];

for (const [name, minimum] of Object.entries(minimumVersions)) {
  const entries = Object.entries(packages).filter(([path]) => path.endsWith(`node_modules/${name}`));
  assert.ok(entries.length, `${name} must appear in package-lock.json`);
  for (const [path, { version }] of entries) {
    if (!version || !/^\d+\.\d+\.\d+$/.test(version) || version.localeCompare(minimum, 'en', { numeric: true }) < 0) {
      belowMinimum.push([path, version, minimum]);
    }
  }
}

assert.deepEqual(belowMinimum, [], 'PostCSS dependencies must meet the patched minimum versions');
console.log('PASS patched PostCSS dependencies');
