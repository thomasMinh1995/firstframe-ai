# Vá dependency phát triển của ESLint

- Issue [#287](https://github.com/thomasMinh1995/firstframe-ai/issues/287).
- Nhánh `fix/eslint-dependency-security` vào `dev`, baseline `7fd02fee3f088a4b32df43636d66f4eea7eb692b`.
- [PR #280](https://github.com/thomasMinh1995/firstframe-ai/pull/280) đã qua bốn check ở head `39d98d71eef2129c39eba6015b82cad59601778c` và squash tại commit baseline.
- Dự toán 60–100 dòng thêm và xóa cho lockfile, test và tài liệu kiểm tra.

## Nghiệm thu

- Trong cây ESLint, nhánh `brace-expansion` 1.x dùng ít nhất `1.1.21`. Nhánh `cross-spawn` 7.x dùng ít nhất `7.1.2`, bản vá ổn định hành vi Windows sau các bản sửa bảo mật. [Thông báo brace-expansion](https://github.com/advisories/GHSA-q2hr-2g5m-vwhr), [phát hành cross-spawn 7.1.2](https://github.com/moxystudio/node-cross-spawn/releases/tag/v7.1.2).
- Cập nhật lockfile theo các ràng buộc version trong manifest. Bản cài production và toàn bộ cây npm đều đạt audit.

## Kiểm chứng

- Chạy `node tests/eslint-dependencies.cjs` từ frontend trước khi sửa. Kỳ vọng RED tại hai nhánh còn cũ. Đối chiếu với `npm audit --package-lock-only` trên baseline.
- Chạy lại test sau khi cập nhật, cài bằng `npm ci`, kiểm tra cây với `npm ls` và chạy audit đầy đủ lẫn production.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong checkout cách ly. CI trình duyệt dùng SQLite tạm và provider giả.
- Tự review toàn bộ diff GitHub và theo dõi mọi check áp dụng cho head PR.

## Kết quả cách ly

- RED xác nhận `brace-expansion@1.1.15` và `cross-spawn@7.0.6` trên `7fd02fe`. Audit baseline báo 2 package bị ảnh hưởng.
- `npm audit fix --package-lock-only --ignore-scripts` cập nhật hai mục lockfile. Sau `npm ci`, GREEN với `brace-expansion@1.1.22` và `cross-spawn@7.1.2`. Cả hai lệnh audit đều trả 0 cảnh báo.
- Typecheck, lint, 34 suite frontend, production build và kiểm tra diff đều đạt.
