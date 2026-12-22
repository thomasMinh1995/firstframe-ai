# PR 14 · Suy ra trạng thái khi góp ý rỗng

Closes #707

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/derive-empty-advice-checks` → `dev` · Sau khi squash PR 5 · Dự toán +253 / −34 = 287 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `16e3af6506e7633b169539e138e8053849c086cb`. Kế thừa [#633](https://github.com/thomasMinh1995/firstframe-ai/pull/633). Dùng lại [#634](https://github.com/thomasMinh1995/firstframe-ai/pull/634) và kiểm tương thích với [#630](https://github.com/thomasMinh1995/firstframe-ai/issues/630).

## Phạm vi và điều kiện nhận

**Chỉ suy ra phần hậu kiểm không áp dụng. Giữ mọi kiểm chứng cứ và đề xuất thật.**

- `backend/app/application/workflow.py` tại bước đọc nhận xét Qwen, `revision_review.py` và `review_failure.py`. Tái dùng #633.
- Giữ `card_review_guidance` cho luồng cũ và hai backend Gemini. Tạo bản dùng để kiểm riêng khỏi đầu ra thô. Khi thực sự không có đề xuất, chỉ suy nhãn hậu kiểm không áp dụng và lý do thích hợp. Không sửa draft_comparison hoặc bằng chứng gốc. Đề xuất có chữ vẫn buộc qua toàn bộ kiểm quyết định, dẫn chứng, ngôn ngữ và công bố. Không mở rộng ngoại lệ Gemini.
- **Quay lui** — Bỏ bước suy nhãn V2, giữ nguyên các kiểm và mã lỗi đã triển khai cho #630. Không sửa nhật ký.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_empty_qwen_advice.py tests/test_decision_checks.py tests/test_critic_optional_advice.py tests/test_plan_review_constraints.py tests/test_bilingual_plan_feedback.py
```

- RED dự kiến — Phản hồi có quan sát hợp lệ, không có đề xuất nhưng điền sai nhãn bị unsafe_suggestion. Thử đồng thời trích sai hoặc thiếu quyết định. Thêm một đề xuất thật vi phạm lựa chọn khác.
- GREEN cần đạt — Chỉ trường rỗng hợp lệ được phục hồi. Trích sai, thiếu thẻ và đề xuất vi phạm bị chặn. Raw và nhật ký lưu bất biến. Đối chiếu lại 56 bản lịch sử nếu có đủ nguồn, giải thích chênh lệch so với 5 bản từng phục hồi. Không lấy 5 làm mục tiêu ép đạt.
- Trên `16e3af650` RED 25 thất bại, 151 qua. GREEN 176 qua. Lỗi ban đầu là unsafe_suggestion trên quan sát có dẫn chứng và không đề xuất sửa. Kiểm cả 3B, 7B, V1, Gemini, nhãn sai, trích sai, thẻ hoặc quyết định thiếu và đề xuất vi phạm lựa chọn khác. Đối chiếu phản hồi gốc, nhật ký và khung sau tải lại.
- Phát lại 56 phản hồi đã lưu cùng nguồn gốc. V1 giữ 4/56. V2 từ 4 lên 9, đúng 5 bản có thể phục hồi trước đó (2 lượt đánh giá, 3 lượt xác nhận). 11 bản còn bị chặn sau khi xử lý nhãn, gồm 9 trích sai, 1 thẻ sai, 1 quyết định sai. Chưa đo lại G2 hay gọi model thật.
- Trong bản sao local tắt dotenv, dùng SQLite và dataset tạm, provider giả. Toàn bộ backend 5749 qua, 1 bỏ qua, 7 cảnh báo. Frontend theo lockfile, kiểm kiểu, lint, 49 bộ test, build và diff sạch. Chrome 320, 390, 1440 px, bộ chọn tắt và bật, 16 tổ hợp ngôn ngữ, bàn phím, lưu chậm và 56/56 ca mobile. Thử nhận khung ban đầu và khôi phục ở cả ba kích thước. Ruff không thêm lỗi.
- Diff thực tế `+226 / −3 = 229` dòng, gồm tài liệu và kiểm thử.
- Xem [kế hoạch](plan.md) và lịch sử PR liên kết với #707 để đối chiếu head, review, CI và SHA squash trên `dev`.
