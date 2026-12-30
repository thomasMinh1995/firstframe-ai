Refs #894

## P27 · Nghiệm thu nhập PDF

- `fix/pdf-import-acceptance` → dev, nền `0029bc3e532f3104497fc58daa9cb39666d2f747`, dự toán 320–475 dòng. [PDF1–PDF6](p19-p28.md) và [báo cáo](p27.md).
- Trên mã nền, chạy `node tests/pdf-reader.browser.cjs`, ca trang ảnh, xoay, chữ ẩn và kiểm hạn mức. Chỉ tính đỏ khi sai kỳ vọng với dữ liệu và môi trường hợp lệ. Chạy lại đúng ca sau sửa.
- Kiểm `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, pytest và [hồi quy](acceptance.md) trên SQLite tạm, Chrome VI/EN và mobile. So sánh theo phim trước và sau duyệt. Kiểm nguồn, người nói, câu cuối, v1 và bản sửa.
- Thử staging trên SHA được phép bằng mẫu tổng hợp. Dừng nếu sai dữ liệu hoặc mất phiên bản. Kiểm khả năng phục hồi trên bản sao, giữ nguyên cờ và dữ liệu tác giả.
- Head, diff, đỏ và xanh · ___
- Nghiệm thu, giới hạn và quyết định P28 · ___
