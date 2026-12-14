const assert = require('node:assert/strict');
const path = require('node:path');
const { readFileSync } = require('node:fs');
const { createElement } = require('react');
const { renderToStaticMarkup } = require('react-dom/server');

require.extensions['.css'] = () => {};
const { default: LandingPage } = require(path.join(process.argv[2], 'LandingPage.js'));
const html = renderToStaticMarkup(createElement(LandingPage, {
  opening: 'Mẹ kéo ghế bên cạnh mình.',
  example: 'Sửa lời thoại của mẹ',
  screenplay: 'Ngồi xuống ăn với mẹ đi.',
}));

assert.match(html, /<img [^>]*alt="[^"]*Huy[^"]*xe đạp[^"]*vải[^"]*"/, 'Show Huy walking his bicycle with the lychees');
assert.match(html, /href="#trich-doan"[^>]*>Đọc trích đoạn/);
assert.match(html, /id="trich-doan"[^>]*tabindex="-1"[^>]*>Mẹ kéo ghế bên cạnh mình\./i);
assert.match(html, /href="#tranh"[^>]*>Xem tranh/);
assert.match(html, /id="tranh"/);
assert.match(html, /href="#kich-ban-mau"[^>]*>Đọc cảnh đã lưu/);
assert.match(html, /id="kich-ban-mau"[\s\S]*Ngồi xuống ăn với mẹ đi\./);

const css = readFileSync(path.join(__dirname, '../app/landing.css'), 'utf8');
assert.match(css, /--landing-charcoal: #202342;/);
assert.match(css, /--landing-peach: #ffba95;/);
assert.match(css, /\.landing-hero \.landing-primary\s*{[^}]*background: var\(--landing-peach\)/);
assert.match(css, /\.landing-script:target/);
console.log('PASS Indigo & Peach landing, illustrated excerpt and saved screenplay links');
