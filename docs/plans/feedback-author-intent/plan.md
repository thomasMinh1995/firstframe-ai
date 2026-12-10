# Góp ý Story plan theo đúng ý đồ và nguồn

- Loại `fix`. [Issue #290](https://github.com/thomasMinh1995/firstframe-ai/issues/290) trong mục 2.2a của [#96](https://github.com/thomasMinh1995/firstframe-ai/issues/96). PR #291, nhánh `fix/feedback-author-intent` từ `dev` `47dba68`, dưới 500 dòng.
- Áp dụng cho tạo đề xuất, tạo nháp tự động và góp ý lại Story plan. Giữ câu hỏi còn mở riêng với đáp án đã chốt. Bảo toàn quote–đích BK-07, phản hồi trung lập và lịch sử khi phản hồi bị từ chối.
- Tiếp tục từ PR head `6c65335` sau kết quả 2/7. Ở ca xung đột, Qwen so draft với từng lựa chọn rồi ưu tiên một phía. Hai ca vi phạm thật thiếu hướng sửa. Các lượt chẩn đoán còn lộ ID tự dẫn, lặp kiểm tra cùng một nguồn và nhầm vi phạm trong bản thảo với tác động của hướng sửa.
- Kiểm trước các điểm cắt được phát biểu rõ là trước và sau cùng một hành động. Khi chúng xung đột trong phạm vi kết thúc đang xét, hỏi tác giả và hiển thị hai nguồn. Các dạng ngữ nghĩa khác đi qua critic.
- Với Qwen 7B tiếng Việt, sinh lần lượt đối chiếu theo khóa quyết định, nhận xét và tác động sau khi làm theo hướng sửa. Mismatch cần hướng sửa cụ thể. Giới hạn ID/cặp card ngay trong schema và lấy quote nguyên văn từ card đã chọn. Giữ nguyên API và định dạng dataset đã ghi của các hợp đồng trước.

## Kiểm chứng

- Chạy RED/GREEN cho `tests/test_story_plan_feedback_sources.py` trên dev và bản sửa. Giữ nguyên các ca trước; kiểm hồi quy dataset, nguồn, đề xuất và ứng dụng trên Chrome 320 px, 390 px, 1440×900.
- Chạy toàn bộ pytest, typecheck, lint, frontend test, production build, diff và browser mobile với SQLite tạm, không nạp `.env`.
- Đọc cả bảy kết quả từ [bộ BK-07 đã khóa](../../evaluations/bk07-quote-target-2026-11-29/README.md) qua pipeline thật. Cùng Qwen 2.5 7B cục bộ, digest `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`, temperature 0,3, num_ctx 16384. Chấm nhãn, căn cứ và hướng xử lý theo kỳ vọng gốc. Chỉ chuyển PR khỏi nháp khi đủ tiêu chí và CI xanh trên head mới.

## Bằng chứng

- PR ban đầu đỏ 8 ca, xanh 12/12 ca API sau khi sửa nguồn. Đợt này thêm 2 ca đỏ trên dev và head cũ về cách xử lý xung đột, hợp đồng hướng sửa và đọc lại bản ghi.
- Lượt cùng schema sau sửa đạt 5/7, tăng từ 2/7 ở head cũ. Câu hỏi chưa tiết lộ, cảnh vẫn ở bếp, hai ca quyền đề xuất và xung đột đều qua. Ca xung đột được đối chiếu trực tiếp từ nguồn tác giả, không cần gửi Qwen.
- Ca tự nhận đã ăn bánh vẫn bị Qwen gán sai là phù hợp. Ca rời bếp có hướng sửa đúng nhưng Qwen đánh dấu hướng đó làm trái lựa chọn. Giữ nguyên guard để chặn phản hồi bất nhất. Hai biến thể chẩn đoán sau đạt 4/7 và 1/3, không dùng.
- Chrome đọc nguồn và nhận Story plan qua ở 320 px, 390 px và 1440×900. Bộ mobile qua 46/46. Typecheck, lint, 34 bộ frontend và production build qua. Giữ PR nháp vì kết quả nội dung chưa đạt.

- Tiếp tục #291 từ dev mới nhất: tái hiện hai lỗi bằng bảy nguồn đã khóa, ưu tiên quyết định cụ thể, đọc lời tự nhận theo người nói và mô tả trạng thái sau sửa trước khi gán nhãn. Giữ guard, một call và nguyên kỳ vọng. Chạy lại API với SQLite tạm trước khi quyết định merge.
- 10/12 qua API với SQLite tạm: trước sửa cả hai lỗi bị gán phù hợp. Ứng viên đạt 7/7 ở lượt đầu và 5/7 ở lượt xác nhận. Lượt sau `reveal` bị gán thiếu căn cứ, `forbidden-present` bị guard chặn vì mục kiểm ý tưởng chung mâu thuẫn.
- Giữ PR nháp. Typecheck, lint, 34 bộ frontend, build, 1008 ca backend (1 bỏ qua) và mobile 46/46 đã qua. Các kiểm tra kỹ thuật chạy độc lập với kết quả model.
