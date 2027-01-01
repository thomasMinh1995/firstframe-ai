Refs #979

## Phân biệt điểm dừng ở lời nói và hành động trong cảnh tiếng Việt

Chọn chỉ dẫn theo thời điểm nói, giữ khoảng lặng và điểm cắt. Không ép mẫu lên sửa khối hoặc tiếng Anh. Kiểm đầu vào Writer và đề xuất, không bật kiểm thứ tự của Ollama. Đánh giá bằng mô hình là bước riêng.

Nền `fix/scene-speech-timing` → `dev` tại `49aaf0219672da606e6a281d5c6e82010f31b780`. Phần độc lập, dự toán 335 dòng thêm và xóa kể cả test và tài liệu.

Kiểm tra bằng `python -m pytest -q backend/tests/test_scene_speech_timing.py` trong checkout riêng với fixture, SQLite tạm và AI tắt. Chạy cùng test trước và sau, kỳ vọng thất bại trên nền rồi đạt khi có thay đổi. Chạy thêm `pnpm typecheck && pnpm lint && pnpm test && pnpm build` trong frontend.
Dừng nếu thay đổi dữ liệu dự án hoặc sai nội dung. Khi cần, hoàn tác riêng commit này và kiểm tra lại luồng cũ trên fixture. Không đổi schema dữ liệu.
