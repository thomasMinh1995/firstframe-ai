# Thu gọn ngữ cảnh Writer

Fix #323 trên `fix/writer-scene-context`, base `dev` tại `8b019811cb8d800a737baad4c8b4bd5f1be188fe`.
PR độc lập với #325 về code. Nghiệm thu chung trên dev sau khi có cả hai và thay đổi thời lượng. Dự toán 230 dòng thêm và xóa.

- Chỉ thu gọn khi yêu cầu đầy đủ vượt ngân sách. Giữ nguyên ý đồ tác giả, cảnh đích, khối đang sửa và mốc vào trực tiếp. Ghi kích thước yêu cầu và ngân sách theo lượt.
- Giữ 422 trước khi gọi model nếu nguồn thiết yếu vẫn vượt giới hạn.
- RED/GREEN với `pytest -q tests/test_writer_scene_budget.py`. Ca ba cảnh cần nhận proposal, giữ mốc và gọi model trong ngân sách. Ca cảnh đích tự vượt ngân sách vẫn cần 422.
- Kiểm suite backend, chuỗi pnpm, browser 320/390 px, review và CI đúng SHA. Tắt dotenv, dùng SQLite tạm.
