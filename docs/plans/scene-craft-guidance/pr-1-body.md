Refs #979

Giữ trình tự, khoảng lặng và mục đích lời thoại khi viết và góp ý cảnh

Kiểm chỉ dẫn từ khung truyện đến Writer và Critic bằng provider giả. Giữ quyền sửa và các quyết định còn mở. Không thêm lần sinh. Khác #18 và #21 ở tiêu chí diễn xuất và nhịp cảnh. Chờ đánh giá chất lượng riêng trước khi kết luận về model.

Kiểm tra `python -m pytest -q backend/tests/test_scene_craft.py`. Kết quả nền, head, kiểm thử mở rộng và số dòng ghi trong PR.

Chỉ thử biến thể Story Planner, Critic, rubric, kiến thức và nhận xét đoạn với FIRSTFRAME_SCENE_CRAFT_TRIAL=true trong tiến trình QA riêng. Mặc định giữ nguyên request đã đo. Tắt cờ và khởi động lại để phục hồi. Chạy thêm test_reference_isolation_evidence.py và test_review_evidence_selection.py.
