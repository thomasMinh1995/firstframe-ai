# PR 15 · Kiểm góp ý theo sự kiện và đoạn kết

Closes #708

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/ground-critic-in-story-beats` → `dev` · Sau khi squash PR 6, 8, 13, 14 · Dự toán +360 / −62 = 422 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `5e10985f7878709def377d570bc20580a05ff061`. Đối chiếu [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) về góp ý có nguồn. Giữ riêng phần rà từng khối của [#470](https://github.com/thomasMinh1995/firstframe-ai/issues/470).

## Phạm vi và điều kiện nhận

**Buộc kiểm chứng phần liên quan kể cả kết, giữ một nhận xét có nguồn.**

- `backend/app/application/revision_review.py`, `workflow._card_review_schema`, `workflow._evaluation_input` và mô-đun mới dự kiến `story_evidence_checks.py`.
- Mở rộng tại điểm gọi `card_review_guidance` của hồ sơ Qwen thử nghiệm. Tạo danh sách kiểm có nguồn cho hành động, lời khóa, vai và điểm dừng trong phạm vi được duyệt. Dùng thẻ và trích dẫn liên tục, tổng hợp về đúng quyết định cha và một nhận xét chính. Giữ thẻ sửa và lân cận, không luôn chọn mở đầu hoặc ép thẻ cuối. Khi sửa, kiểm mọi điều còn lại sau áp dụng giả định. Giữ một lần gọi hoặc đường quyết định bằng mã đã có.
- **Quay lui** — Dùng lại đường góp ý cũ đã kiểm với mã lỗi rõ. Giữ bản khung hợp lệ. Không chuyển cảnh báo thành kết quả đạt.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_story_evidence_checks.py tests/test_critic_final_cut.py tests/test_critic_card_alignment.py tests/test_critic_evidence_quotes.py tests/test_review_quote_target.py tests/test_story_plan_review_contract.py
```

- RED dự kiến — Cùng thẻ mở đầu đúng, một bản kết sai, một bản kết đúng. Đổi vị trí thẻ, quote không khớp thẻ chính, sai vai trong lời khóa, hai điều chung một idea, và gợi ý sửa lỗi này tạo lỗi khác.
- GREEN cần đạt — Fixture phát hiện đúng vi phạm có đủ trích dẫn và không bịa lỗi ở bản sạch. Thiếu chứng cứ không được báo đã kiểm xong. Giữ mọi kiểm nguồn trước công bố. Đo trên khung cố định ở PR 18, không lấy tỷ lệ JSON làm điều kiện thắng.
- Trên `5e10985f7` RED 22 thất bại, 163 qua. GREEN 185 qua. Cùng mở đầu, kết khác nhau. Kiểm đảo thẻ và vai, gán sai người nói, mất hoặc lặp ID, trích sai thẻ, gán nhầm cha, kết quả chưa rõ và gợi ý mới trái lựa chọn. Lượt đầu phát hiện lời dẫn có thể ở thẻ liền sau câu trích. Giữ cả hai thẻ theo nguồn và không coi tên người nói là hành động mới.
- 20/20 ca HTTP giả trên cấu hình Ollama 3B và 7B, VI và EN. Mỗi ca gửi một lần và kiểm ba mốc. Chấp nhận bản sạch, công bố đúng một lỗi có nguồn, chặn bỏ sót, thiếu dẫn chứng và sửa gây lỗi. Chưa đánh giá khả năng tự phát hiện của model.
- Trong bản sao local tắt dotenv, dùng SQLite và dataset tạm, provider giả. Toàn bộ backend 5786 qua, 1 bỏ qua, 7 cảnh báo. Frontend theo lockfile, kiểm kiểu, lint, 49 bộ test, build và diff sạch. Chrome 320, 390, 1440 px, bộ chọn tắt và bật, 16 tổ hợp ngôn ngữ, bàn phím, lưu chậm và 56/56 ca mobile. Thử nhận khung ở cả ba cỡ. Đọc checkpoint, tiêu điểm và thứ tự dàn cảnh ở 320, 390, 768 và 1440 px. Tương phản tiêu đề ít nhất 9,20∶1. Ruff không thêm lỗi.
- Diff thực tế `+488 / −11 = 499` dòng, gồm tài liệu và kiểm thử.
- Xem [kế hoạch](plan.md) và lịch sử PR liên kết với #708 để đối chiếu head, review, CI và SHA squash trên `dev`.
