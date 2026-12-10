const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');

const css = readFileSync(path.join(__dirname, '../app/landing.css'), 'utf8');
function color(token) {
  const value = css.match(new RegExp(`--landing-${token}: (#[0-9a-f]{6})`, 'i'))?.[1];
  assert.ok(value, `Landing has a ${token} color`);
  return value;
}

function luminance(hex) {
  const linear = hex.slice(1).match(/../g).map(pair => {
    const channel = parseInt(pair, 16) / 255;
    return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2];
}

const paper = color('paper');
const action = color('action');
assert.equal(paper, '#fffefa');
assert.equal(action, '#305e4b');
const pairs = [
  [color('light'), color('charcoal')],
  [color('ink'), paper],
  [paper, action],
];
for (const [foreground, background] of pairs) {
  const [lighter, darker] = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
  assert.ok((lighter + 0.05) / (darker + 0.05) >= 4.5, `${foreground} on ${background}`);
}
assert.match(css, /\.landing [^{\n]*:focus-visible\s*{[^}]*outline:/);
console.log('PASS landing paper, action color, text contrast and keyboard focus');
