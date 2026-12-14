const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');

const output = path.join(process.argv[2], 'LandingPage.js');
assert.ok(fs.existsSync(output), 'The public landing layout must be available to render');
require.extensions['.css'] = () => {};
const { default: LandingPage } = require(output);
const html = renderToStaticMarkup(React.createElement(LandingPage, {
  opening: 'Trích đoạn mở đầu',
  example: 'Các bước làm ví dụ',
  screenplay: 'Nội dung kịch bản',
}));

assert.equal((html.match(/<h1[ >]/g) ?? []).length, 1);
const title = html.match(/<h1[^>]*>(.*?)<\/h1>/)?.[1] ?? '';
assert.equal(title.replace(/<[^>]+>/g, ''), 'Từ một khoảnh khắc đời thường đến kịch bản phim ngắn đầu tiên');
assert.equal((html.match(/href="\/workspace">Bắt đầu viết/g) ?? []).length, 2);
assert.match(html, /href="#vai-dau-mua">Xem một ví dụ/);
assert.match(html, /<section[^>]*id="vai-dau-mua"/);
assert.match(html, /<h1[\s\S]*Trích đoạn mở đầu[\s\S]*Vải đầu mùa[\s\S]*Các bước làm ví dụ[\s\S]*Kịch bản mẫu[\s\S]*Nội dung kịch bản[\s\S]*Bắt đầu viết/);
console.log('PASS landing heading, section order and two workspace links');
