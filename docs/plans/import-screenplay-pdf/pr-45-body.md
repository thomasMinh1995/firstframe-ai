Refs #894

## P45 · Đối chiếu cặp thoại cùng trang

- `docs/pdf-same-page-pair` → `dev`, nền `2ef718b1b54b812f269e4a538413ae2ad8156366`. [Kết quả](p44-p46.md#p45-result). Dự toán 30–80 dòng, chỉ tài liệu.
- Đối chiếu 9 ứng viên với toàn lượt trong PDF. Chỉ mở rộng P40 nếu có cặp an toàn và giảm tổng thao tác so với P42.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chạy `node tests/pdf-import.browser.cjs` với mẫu tổng hợp, API mô phỏng và các cờ QA nhập kịch bản, PDF, ngôn ngữ giao diện.
- Đỏ/xanh · N/A vì dừng khảo sát, không đổi hành vi sản phẩm.
- Kết quả và giới hạn · ___
- Head, diff và kiểm tra tại máy · ___
