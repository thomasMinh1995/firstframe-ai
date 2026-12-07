const assert = require('node:assert/strict');
const {packages} = require('../package-lock.json');

const versions = [
  ['next', packages['node_modules/next']?.version, '15.5.29'],
  ['sharp', (packages['node_modules/next/node_modules/sharp'] ?? packages['node_modules/sharp'])?.version, '0.35.5'],
];
const belowMinimum = versions.filter(([, version, minimum]) =>
  !version || !/^\d+\.\d+\.\d+$/.test(version) || version.localeCompare(minimum, 'en', {numeric: true}) < 0,
);
assert.deepEqual(belowMinimum, [], 'Image optimizer dependencies must meet the patched minimum versions');
console.log('PASS patched Next.js image optimizer dependencies');
