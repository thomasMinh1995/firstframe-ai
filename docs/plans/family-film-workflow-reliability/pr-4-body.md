## Xác minh nguồn của góp ý Critic trên Gemini

Refs #356 · `fix/validate-critic-evidence-on-gemini` → dev `2be67e46f24e9f0ca4a85c0fe2643ef7950fd39b` · Dự toán 300 dòng.

Kiểm cả nháy đơn thẳng và cong trong nhận xét của Critic. Dấu nháy trong từ được giữ. Chỉ chấp nhận câu trích giới hạn được ghi rõ nguồn, trùng đúng quyết định đang xét và đã có dẫn chứng từ bản thảo. Kiểm luồng thủ công và tự động. Lỗi góp ý không thay bản đang viết.

Phát lại BK-07 hai lượt đều 7/7, khớp cả nhãn, nhận xét và ghi chú. Nhóm mở rộng vẫn 3/4 do gate-question giữ nhãn chưa rõ. Sáu phản hồi Gemini trên đúng yêu cầu lưu có ba lỗi đối chiếu bằng chứng hoặc kiểm đề xuất. Khi đổi phiên bản, tách riêng đầu vào và schema đã đổi. Bản phát lại 301 giây thiếu một phản hồi kiểm cảnh, còn cờ cảnh báo ở lượt sinh cũ chưa cho biết nguyên nhân. Giữ issue để nghiệm thu Gemini mới.

- `python -m pytest -q tests/test_critic_evidence_quotes.py tests/test_critic_author_choices.py tests/test_story_plan_review_contract.py tests/test_revision_review.py`. 18/33 trượt trên dev, sau sửa 33/33 và 188 bài liên quan đạt. Backend 2.760 đạt, 1 bỏ qua.
- Dùng checkout sạch, tắt dotenv, SQLite và dữ liệu QA tạm. Frontend đạt typecheck, lint, 39 bộ test, build và git diff --check. Kiểm trình duyệt luồng kịch bản 320 và 390 px đạt 50/50. Tự review diff trên GitHub và kiểm đúng SHA trước khi squash.
- Giới hạn diff. Tổng 139 dòng (thêm 130, xóa 9). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
