## Kiểm phục hồi sau Gemini 429 và 503

Refs #348 · `fix/recover-draft-checkpoints-after-provider-errors` → dev · 350 dòng dự kiến.

Phát lại lỗi dịch vụ với provider mô phỏng. Phân biệt từ chối rõ ràng, yêu cầu chưa gửi và kết quả chưa rõ. Giữ checkpoint, cấu hình, cảnh đã đạt, giới hạn gọi và ngân sách. Không tự gửi lại khi chưa rõ kết quả hay tạo trùng. Kiểm tiếp tục qua API và UI, không cố làm cạn quota thật. Chỉ sửa lỗi tái hiện, ghi báo cáo nếu hành vi đã đúng.

Dự kiến kiểm `python -m pytest -q tests/test_provider_checkpoint_recovery.py` cùng các yêu cầu trong [kế hoạch](plan.md). Ghi SHA nền, kết quả và kích thước diff khi triển khai.
