Refs #894

## P25 · Chỉ dẫn và thứ tự đọc

- `fix/pdf-special-directions` → dev, nền `45c5ccb756657ace9fed3e5dc7e6225799705bfa`, dự toán 130–240 dòng. [Phạm vi và nghiệm thu](p19-p28.md).
- Chạy `node tests/pdf-dialogue.cjs`, `node tests/pdf-review.cjs "$OUT"` với mã đã biên dịch và `node tests/pdf-import.browser.cjs` trước và sau sửa. Kỳ vọng phát hiện tên giả, chặn duyệt chung thứ tự rồi kiểm đúng từng dòng.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, pytest, Chrome VI/EN, mobile và kiểm thử lưu SQLite theo [hướng dẫn](acceptance.md). Đối chiếu MIX-2 và nguồn A–E cục bộ.
- Dừng nếu mất nguồn, sai thứ tự, nhầm chỉ dẫn thành thoại hoặc cho gửi trước xác nhận. Hoàn tác PR và kiểm lại dự án gốc cùng bản v1. Giữ hợp đồng v2, vai hiện có và cờ phát hành.
- Head, diff, đỏ và xanh · ___
