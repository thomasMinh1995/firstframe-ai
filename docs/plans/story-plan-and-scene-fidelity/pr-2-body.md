# Phân biệt thẻ nội dung với cảnh khi Gemini góp ý

Closes #647

Fix · `fix/ground-story-plan-scene-count` → `dev` · Nền thực tế `___` · Dự toán +355 / −37 = 392 dòng.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 2 · Tách ranh giới cảnh khỏi cách chia thẻ ở đề cương. So khớp bên trong phần nguồn Critic được phép đọc.

## Thay đổi và kiểm tra

- Hướng dẫn Gemini VI/EN và kiểm chứng góp ý về số cảnh. Giữ trích dẫn, các lựa chọn khác, ngưỡng an toàn, hash cấu hình và checkpoint.
- Từ `backend/`, chạy `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local python -m pytest -q tests/test_critic_card_alignment.py tests/test_plan_review_constraints.py tests/test_critic_evidence_quotes.py tests/test_scene_count.py` trong môi trường kiểm thử cách ly.
- **Đỏ dự kiến** — Nhận xét dựa duy nhất vào ba phần hoặc sáu thẻ vẫn được chấp nhận dù đúng hai cảnh. Tên ca và bằng chứng trước sửa — ___.
- **Xanh dự kiến** — Tách hay gộp thẻ cho cùng kết luận. Ca thứ ba có thật, sai địa điểm cùng ràng buộc và thiếu bằng chứng được xử lý riêng. Kết quả trên cùng ca — ___.
- Kiểm hai backend Gemini, hai trạng thái cờ song ngữ, ca sửa một phần và provider ngoài Gemini. Không dùng đầu ra Writer để quyết định góp ý ở bước trước.

## Bằng chứng trước khi đề nghị duyệt

- SQLite tạm, transport giả, đếm lượt gửi và kiểm tra dữ liệu sau tải lại — ___.
- Hồi quy backend, kiểm frontend, mobile khi áp dụng và kiểm diff — ___.
- SHA kiểm tra, tổng dòng thực tế thêm và xóa, giới hạn 499 dòng — ___.
- Phần còn chưa xác minh và cách hoàn tác — ___. Không thay billing, IAM hoặc cấu hình mặc định.
