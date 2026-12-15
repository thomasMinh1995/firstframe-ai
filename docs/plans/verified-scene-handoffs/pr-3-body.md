## Tách lời kể khỏi lời nhân vật và kiểm trích dẫn của Critic

Refs #356 · `fix/ground-critic-quotes-and-dialogue` → dev `29b1f8ee3c37eda15ea4409db15c42f0821a9e98` · Dự kiến 360 dòng.

Ưu tiên một trích dẫn liên tục trong một thẻ. Khi ghép thẻ phải cùng đoạn, liền nhau và giữ nguyên dấu phân cách. Chỉ công bố lỗi xưng hô có căn cứ trên chính thẻ đang xét. Tôn trọng quy định rõ của tác giả về lời kể, câu bắt buộc và quyền im lặng. Phản hồi sai bị loại, vẫn tiếp tục từ Story Plan.

- `python -m pytest -q tests/test_critic_dialogue_evidence.py tests/test_critic_evidence_quotes.py tests/test_revision_review.py`. 26/44 ca mới trượt trên dev, sau sửa đạt 44/44 và 259 bài liên quan. Backend đạt 2.924 bài, bỏ qua một bài lịch sử, 7 cảnh báo.
- Checkout riêng, tắt dotenv, dữ liệu và SQLite tạm. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm luồng kịch bản ở 320 và 390 px đạt 50/50.
- Phản hồi Gemini đã lưu ở #460 có 3/6 dẫn chứng đúng. Đối chứng chỉ thay 3 trích dẫn sai trong bộ nhớ vẫn bị chặn vì nhầm lời kể. BK-07 phát lại đúng nhãn và nội dung 7/7 hai lượt. Nhóm mở rộng đúng 3/4 nhãn, còn sai gate-question. Đây là phát lại, chưa có điểm sinh mới cho prompt và mô tả schema vừa sửa.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 266 dòng thay đổi (thêm 253, xóa 13). Soát diff GitHub và CI ở đúng head trước khi squash.
