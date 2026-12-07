# SEC-01 · Vá bộ tối ưu ảnh Next.js

- Issue [#245](https://github.com/thomasMinh1995/firstframe-ai/issues/245).
- Nhánh `fix/next-image-security`, PR vào `dev`, baseline `f6f4920b8302ad1eab2970180769c7155a70b7d4`.
- Dự toán 350–499 dòng thêm và xóa, phần lớn là lockfile. Đo lại sau khi npm sinh lockfile.

## Phạm vi và nghiệm thu

- Nâng Next.js trong dòng 15.5 lên ít nhất `15.5.29`. Bảo đảm Next.js cài được `sharp >= 0.35.5` từ lockfile.
- Giữ kiểm tra phiên bản trong bộ test frontend. Kiểm tra bản cài thực tế phân giải đúng `sharp` và tạo được PNG nhỏ.
- Dùng checkout cách ly với `npm ci` và không mang tệp môi trường vào checkout. CI trình duyệt dùng fixture SQLite thử nghiệm của repo.
- Xong SEC-01 trước khi cập nhật PostCSS trên cùng lockfile. Việc phát hành xác thực sang `main` thuộc SEC-02.

## Kiểm chứng

- RED đã xác nhận tại baseline với `node frontend/tests/image-optimizer-dependencies.cjs`. Phát hiện `next@15.5.19` và `sharp@0.34.5`.
- GREEN với cùng lệnh sau khi cập nhật lockfile. Sau `npm ci`, Next.js `15.5.29` dùng `sharp 0.35.6` và tạo được PNG.
- Chuỗi frontend đã qua với 32 bộ test. Lệnh `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Đối chiếu diff với `origin/dev`, tự review PR và theo dõi mọi check áp dụng trên head PR.

## Cập nhật PR #246

- Hợp nhất `dev` tại `fa9923ded2f56816c3cd6c4e95dbb48e9ddba195` vào nhánh PR và làm lại lockfile với các dependency mới từ `dev`.
- Test phiên bản trên lockfile của `dev` vẫn RED. Lockfile đã cập nhật GREEN với Next.js `15.5.29`, sharp `0.35.6` và kiểm tra tạo PNG từ bản cài thực tế.
