# SEC-10 · Vá cây phụ thuộc PostCSS của Next.js

- Issue [#279](https://github.com/thomasMinh1995/firstframe-ai/issues/279).
- Nhánh `fix/postcss-security`, base `dev`, SHA `9d76848a654772b8d47d5a3456323ef3a350f7b3`.
- PR phụ thuộc [#246](https://github.com/thomasMinh1995/firstframe-ai/pull/246) đã qua đủ bốn check tại head `caa8738ba871a3391248a298e3ec8463e0af6522` và squash vào `dev` ở SHA baseline trên.
- Dự toán 50–100 dòng thêm và xóa, gồm manifest, lockfile, test và plan.

## Nghiệm thu

- Next.js dùng PostCSS từ `8.5.34`, với `nanoid >= 3.3.20` và `source-map-js >= 1.2.4` theo các mức dependency của bản PostCSS này.
- `npm audit --omit=dev` hết cảnh báo cho các package trong cây PostCSS. Bản production build và kiểm thử trình duyệt đều đạt. [PostCSS](https://github.com/postcss/postcss/security/advisories), [nanoid](https://github.com/advisories/GHSA-2v37-7h3g-55p8), [source-map-js](https://github.com/advisories/GHSA-68fv-2mgg-jv7q).

## Kiểm chứng

- Chạy `node tests/postcss-dependencies.cjs` từ frontend trên baseline. Kỳ vọng RED với các phiên bản cũ trong lockfile. Sau cập nhật, chạy lại cùng test và kiểm tra phiên bản thực tế qua `npm ls`.
- Cài bằng `npm ci`, chạy audit và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong checkout cách ly. CI trình duyệt dùng fixture với SQLite tạm và provider giả.
- Đối chiếu toàn bộ diff PR vào `dev`, tự review và theo dõi đủ bốn check trên head chính xác.

## Kết quả cách ly

- RED trên `9d76848` với PostCSS `8.4.31`, nanoid `3.3.15` và source-map-js `1.2.1`. GREEN sau `npm ci` với PostCSS `8.5.34`, nanoid `3.3.20` và source-map-js `1.3.0`.
- Audit production giảm từ 4 xuống 0 cảnh báo. Audit toàn bộ còn 2 cảnh báo giống baseline ở dependency phát triển của ESLint, gồm brace-expansion và cross-spawn.
- Toàn bộ 33 suite frontend, typecheck, lint, production build và kiểm tra diff đều đạt.
