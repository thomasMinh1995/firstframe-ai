Refs #979

## Giữ trình tự, khoảng lặng và mục đích lời thoại khi viết và góp ý cảnh

Kiểm chỉ dẫn từ khung truyện đến Writer và Critic bằng provider giả. Giữ quyền sửa và các quyết định còn mở. Không thêm lần sinh. Khác #18 và #21 ở tiêu chí diễn xuất và nhịp cảnh. Chờ đánh giá chất lượng riêng trước khi kết luận về model.

Nền `feat/scene-craft-guidance` → `dev` tại `49aaf0219672da606e6a281d5c6e82010f31b780`. Phần độc lập, dự toán 365 dòng thêm và xóa kể cả test và tài liệu.

Kiểm tra bằng `python -m pytest -q backend/tests/test_scene_craft.py` trong checkout riêng với fixture, SQLite tạm và AI tắt. Chạy cùng test trước và sau, kỳ vọng thất bại trên nền rồi đạt khi có thay đổi. Chạy thêm `pnpm typecheck && pnpm lint && pnpm test && pnpm build` trong frontend.
Dừng nếu thay đổi dữ liệu dự án hoặc sai nội dung. Khi cần, hoàn tác riêng commit này và kiểm tra lại luồng cũ trên fixture. Không đổi schema dữ liệu.

Chỉ thử biến thể Story Planner, Critic, rubric, kiến thức và nhận xét đoạn với FIRSTFRAME_SCENE_CRAFT_TRIAL=true trong tiến trình QA riêng. Mặc định giữ nguyên request đã đo. Tắt cờ và khởi động lại để phục hồi. Chạy thêm test_reference_isolation_evidence.py và test_review_evidence_selection.py.
