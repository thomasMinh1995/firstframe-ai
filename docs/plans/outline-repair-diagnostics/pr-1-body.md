Refs #803

## Phạm vi

Nêu đúng hành động cần kiểm trong một lần sửa, giữ bằng chứng và mã lỗi cho các vi phạm độc lập.
Giữ nguyên quyết định chặn và giới hạn gọi. Chi tiết trong [kế hoạch](docs/plans/outline-repair-diagnostics/plan.md).

## Bằng chứng

- Nền và head đã kiểm ___
- Đỏ rồi xanh và môi trường ___
- Benchmark cục bộ, test hồi quy, frontend và mobile ___
- Kiểm diff và số dòng ___

Chưa gọi Gemini thật, chưa deploy. Policy 2 chặn tiếp tục run khác cấu hình để tránh phát lại sai.
Nếu có hồi quy, hoàn tác thay đổi và kiểm bản đã lưu, số lượt gửi cùng PDF theo kế hoạch.
