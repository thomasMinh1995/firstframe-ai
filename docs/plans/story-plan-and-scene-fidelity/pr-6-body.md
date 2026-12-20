# Sửa đường góp ý đã xác định nguyên nhân và kiểm tra đọc lại

Closes #648

Fix · `fix/restore-validated-plan-reviews` → `dev` · Nền thực tế `___` · Dự toán +256 / −32 = 288 dòng.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 6 · Chỉ mở sau khi tái hiện được lỗi, xác định ranh giới thất bại và có đối chứng hợp lệ trong cùng điều kiện.

## Thay đổi và kiểm tra

- Ghi nguyên nhân đã chứng minh và phép thử loại trừ các giả thuyết khác tại đây — ___. Chỉ sửa đường lỗi tương ứng.
- Từ `backend/`, chạy `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_gemini_provider.py tests/test_completed_critic_failures.py tests/test_story_plan_review_contract.py tests/test_plan_review_constraints.py tests/test_draft_runs.py` trong môi trường kiểm thử cách ly.
- **Đỏ dự kiến** — Ca thu hẹp gây lỗi tại bước ___, khác đối chứng ở ___. Tên ca và bằng chứng trước sửa — ___.
- **Xanh dự kiến** — Góp ý hợp lệ lưu một lần và đọc lại đúng phiên bản, kể cả `passed=false`. Kết quả không an toàn vẫn bị chặn và nháp vẫn đọc được. Kết quả trên cùng ca — ___.
- Kiểm tạo nháp, góp ý riêng, streaming và tiếp tục. Phân biệt bằng chứng ngoại tuyến với staging. Nếu chưa đáp ứng nghiệm thu, giữ #648 mở và chưa dùng từ khóa đóng.

## Bằng chứng trước khi đề nghị duyệt

- SQLite tạm, transport giả, đếm lượt gửi và kiểm tra dữ liệu sau tải lại — ___.
- Hồi quy backend, kiểm frontend, mobile khi áp dụng và kiểm diff — ___.
- SHA kiểm tra, tổng dòng thực tế thêm và xóa, giới hạn 499 dòng — ___.
- Phần còn chưa xác minh và cách hoàn tác — ___. Không thay billing, IAM hoặc cấu hình mặc định.
