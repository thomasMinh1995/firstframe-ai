# Chốt kịch bản thử nghiệm và tiêu chí phát hành

Closes #580

Giai đoạn 2 · [Công việc 28](giai-doan-2.md) · `docs/writing-language-evaluation` → `dev` · nền thực hiện `a1ef091bb54e399771ed373ef36d02b207cdbe0f` · sau PR 01, 27 · dự toán 415 dòng.

Ghi bộ mẫu, bốn hướng ngôn ngữ, cách đếm kết quả, kiểm hồi quy và tiêu chí dừng trước khi sửa prompt. Gắn liên kết giai đoạn 2 vào bảng mốc. Phạm vi chính gồm giai-doan-2.md, mẫu 28–44 và liên kết từ plan.md.

- Đối chiếu tài liệu — Kiểm đường dẫn tương đối, số mẫu, cách tính mẫu số và tổng dòng tài liệu.
- RED/GREEN không áp dụng. Điều kiện đạt — Mỗi ca có nguồn, đích, thao tác, kết quả cần đọc và lỗi phải ghi. Tách kiểm mã nguồn, chạy lại dữ liệu và chạy mô hình thật.
- [x] RED/GREEN không áp dụng cho tài liệu. Đã đối chiếu 17 issue với 17 mẫu PR, kiểm đường dẫn tương đối và ngân sách 2 lượt chẩn đoán cộng 3 × 32 lượt, tối đa 32 lần gọi mỗi lượt. Giữ 16 tổ hợp kiểm giả tách khỏi đánh giá mô hình.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Tổng +409 / −4. Xem SHA và kiểm tra CI tại PR.
