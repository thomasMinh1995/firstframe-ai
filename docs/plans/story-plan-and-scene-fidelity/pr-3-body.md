# Chuyển hành động đã chốt từ đề bài sang đề cương và dàn cảnh

Refs #297

Fix · `fix/preserve-author-action-sequence` → `dev` · Nền `a907b1b16c91bb4abdbf246fb03200dccdf5a3ea` · Mã kiểm thử `5661813a734fabfe462f99ddc52002c4376eacf0`.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 3 · +365 / −17 = 382 dòng.

## Thay đổi

- Khi tác giả chốt đúng hai cảnh, nêu hai địa điểm khác nhau và có một chỗ chuyển rõ, giữ nguyên hai phần văn xuôi tiếng Việt làm `author_scene_requirements`. Giữ ưu tiên cho chỉ dẫn đánh số. Tính lại từ phiên bản đã chọn, gồm cả câu trả lời làm rõ.
- Chuyển người, đối tượng và quan hệ thứ tự có nguồn cho Planner. Chặn đề cương AI đảo thứ tự rõ ràng trước Critic. Đề cương tóm tắt vẫn có thể lược chi tiết vì dàn cảnh nhận mốc trực tiếp từ đề bài.
- Không gán cảnh từ số hồi, câu trích, phủ định hay lời kể. Khi có nhiều cách hiểu, giữ nội dung nguồn để tác giả quyết định. Thêm phiên bản quy tắc vào cấu hình checkpoint.

## Bằng chứng

- **Đỏ** · 5 ca trượt ở `test_author_action_sequence.py` trên `a907b1b`, gồm `test_scope_preserves_verbatim_events_without_locking_story_sections` và kiểm đề cương đặt hành động sai thời điểm trước khi góp ý.
- **Xanh** · 617 ca liên quan đạt, gồm hai câu chuyện, thay đổi câu trả lời, tình huống không chắc chắn, kiểm tải lại sau lỗi và chặn tiếp tục khi cấu hình cũ. Dùng SQLite tạm, tắt dotenv và provider giả.
- Backend đạt 4.796 ca, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo Pydantic. Frontend đạt typecheck, lint, 47 bộ test, build, kiểm diff và 56/56 ca Chrome ở 320/390 px. Đã so ba đề cương cũ ngoại tuyến, không đưa dữ liệu của các lượt chạy vào Git.
- Bước tiếp theo kiểm dàn cảnh và Writer. Giữ #297 mở cho yêu cầu thời lượng và hai phim gia đình. Có thể hoàn tác PR này sau các phần phụ thuộc. Không đổi billing, IAM hoặc cấu hình staging.
