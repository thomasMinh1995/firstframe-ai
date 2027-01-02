Refs #894

## P43 · Chuyển cảnh trước tiêu đề trong PDF

- `fix/pdf-action-review` → `dev`, nền `90901505f56d3a312f472a0490ee04ae39ded2ce`. [Kế hoạch và mẫu khảo sát](p41-p43.md). Dự toán 90–180 dòng gồm test, tài liệu.
- Chỉ nhận hai dạng nhãn đứng riêng bên phải trước tiêu đề cùng trang. Dừng nếu khác dự kiến ngoài C342, C1479, C4203 hay đổi văn bản, cảnh, người nói, chặn.
- Từ frontend chạy `node tests/pdf-dialogue.cjs`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `node tests/pdf-import.browser.cjs` và `node tests/pdf-reader.browser.cjs`. Kỳ vọng trước sửa là hành động có cờ, sau sửa là chuyển cảnh giữ nguyên chữ.
- Đỏ và xanh · ___
- Head và diff · ___
- Hồi quy, staging và giới hạn · ___
