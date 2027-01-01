Refs #979

## Chuẩn bị thứ tự khối và hợp đồng sinh cảnh cho Ollama

Kiểm tên trùng động từ, lời khóa, điểm dừng, từ chối lượt mơ hồ và schema tùy chọn. Không đổi schema công khai hoặc tự bật nhánh Writer. Sau squash mới nối kiểm hành động, rồi Writer và preview. #291 xử lý góp ý Story Plan riêng.

Nền `feat/scene-block-contract` → `dev` tại `49aaf0219672da606e6a281d5c6e82010f31b780`. Phần độc lập, dự toán 465 dòng thêm và xóa kể cả test và tài liệu.

Kiểm tra bằng `python -m pytest -q backend/tests/test_scene_contract.py` trong checkout riêng với fixture, SQLite tạm và AI tắt. Chạy cùng test trước và sau, kỳ vọng thất bại trên nền rồi đạt khi có thay đổi. Chạy thêm `pnpm typecheck && pnpm lint && pnpm test && pnpm build` trong frontend.
Dừng nếu thay đổi dữ liệu dự án hoặc sai nội dung. Khi cần, hoàn tác riêng commit này và kiểm tra lại luồng cũ trên fixture. Không đổi schema dữ liệu.
