# Phân biệt thẻ nội dung với cảnh khi Gemini góp ý

Closes #647

Fix · `fix/ground-story-plan-scene-count` → `dev` · Nền `e16af50016478ec06f96a9732ef56b63fe426cab` · Mã kiểm thử `ec85dd5112af509286cbc83ab4c62769440927ea`.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 2 · +282 / −13 = 295 dòng.

## Thay đổi

- Hướng dẫn Gemini VI/EN phân biệt ranh giới cảnh có nguồn với thẻ, hồi, đoạn, địa điểm và giới hạn của tác giả. Hash `gemini_plan_review` thay đổi theo hướng dẫn. Giữ nguyên provider khác.
- Sau khi kiểm trích dẫn và độ an toàn, từ chối nhận xét sai số cảnh dựa vào bố cục bằng `invalid_decision`. Chấp nhận cảnh thứ ba có chỉ dẫn cụ thể trong phần được trích, giữ lỗi địa điểm thật và câu hỏi khi chưa đủ bằng chứng.
- Không tự đổi thành đạt, sửa bản lưu hay gửi lại. Bước góp ý có thể cảnh báo nếu Gemini vẫn trả nhận xét sai. Đây là kiểm chứng có giới hạn, chưa bao quát mọi cách diễn đạt tự nhiên.

## Bằng chứng

- **Đỏ** · `python -m pytest -q tests/test_critic_scene_count.py tests/test_plan_review_constraints.py` trượt 34 ca, trong đó có `test_structure_cannot_prove_a_scene_violation`. Bổ sung 6 ca trượt khi kiểm ghi chú sản xuất, cách diễn đạt khác và chuyển cảnh được trích.
- **Xanh** · 468 ca liên quan đạt, gồm thay đổi cách chia thẻ, phạm vi trích dẫn, trả lời làm rõ, hai chế độ song ngữ và hai đường Gemini. Kiểm tạo nháp, góp ý thường và stream, giữ bản lưu, số lượt gọi và `unsafe_suggestion`.
- SQLite tạm, tắt dotenv, dùng transport giả. Backend đạt 4.762 ca, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo Pydantic. Frontend đạt typecheck, lint, 47 bộ test, build, kiểm diff và 56/56 ca Chrome ở 320/390 px.
- Có thể hoàn tác riêng PR này. Chưa gọi model thật. Giữ nguyên billing, IAM, cấu hình staging và hạn mức.
