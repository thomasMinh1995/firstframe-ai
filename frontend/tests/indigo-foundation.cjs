const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const css = fs.readFileSync(path.join(__dirname, '../app/globals.css'), 'utf8');
const root = css.match(/:root\s*\{([^}]+)\}/)[1];
const colors = Object.fromEntries([...root.matchAll(/--([\w-]+):\s*(#[\da-f]{6})\s*;/gi)]
  .map(([, name, hex]) => [name, hex.toLowerCase()]));

function luminance(token) {
  assert.ok(colors[token], 'Missing color for ' + token);
  const channels = colors[token].slice(1).match(/../g).map(pair => {
    const value = parseInt(pair, 16) / 255;
    return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
  });
  return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
}

function check(a, b, threshold = 4.5) {
  const [low, high] = [luminance(a), luminance(b)].sort((x, y) => x - y);
  const ratio = (high + 0.05) / (low + 0.05);
  assert.ok(ratio >= threshold, a + ' on ' + b + ' has contrast ' + ratio);
}

assert.equal(colors.background, '#f5f3ef', 'Indigo & Peach workspace background');
assert.equal(colors.indigo, '#202342');
assert.equal(colors.peach, '#ffba95');
assert.equal(colors.panel, '#fffdf7');
assert.notEqual(colors.field, colors.line);
for (const surface of ['panel', 'background', 'soft']) {
  for (const text of ['foreground', 'muted', 'accent', 'accent-strong']) check(text, surface);
  for (const control of ['field', 'focus']) check(control, surface, 3);
}
for (const surface of ['accent', 'accent-hover']) check('on-accent', surface);
check('light', 'indigo');
check('peach', 'indigo');
check('peach-hover', 'indigo');
console.log('PASS Indigo & Peach text, fields, focus, header and action states');
