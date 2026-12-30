Refs #356
Refs #353

## Diễn đạt vị trí hai đoạn khi Critic trả về mã nội bộ

Nhánh `fix/critic-feedback-references` vào dev từ `0029bc3e532f3104497fc58daa9cb39666d2f747`.

Ca 02 nhận HTTP 200 ở bước Critic nhưng bị chặn vì mã thẻ nằm trong nhận xét. Khi đổi riêng lựa chọn nguồn, bộ kiểm xuất bản vẫn từ chối. Cần hiển thị nhận xét đúng ngôn ngữ với hai trích dẫn, giữ nguyên phản hồi đã lưu và mọi điều kiện an toàn.

### Cách xử lý

- Chỉ thay cách gọi vị trí trong bản nhận xét và gợi ý dùng để hiển thị. Dùng thứ tự trong bản thảo để gọi đoạn trước hay sau. Thẻ chính luôn là đích sửa. Bản ghi Gemini, chỉ dẫn, schema, khóa yêu cầu và số lần gọi giữ nguyên.
- Khi thiếu liên kết thứ hai, chỉ khôi phục nếu nhận xét và quyết định cùng báo `mismatch`, thẻ chính khớp `draft_quote`, quyết định có đúng hai nguồn khác nhau, cả nhận xét lẫn lý do đều dẫn chính xác hai nguồn này. Không lấy nguồn từ gợi ý hay từ quyết định khác.
- Giữ nguyên câu trích của tác giả. Mã lạ, vị trí không nhận diện được và trường hợp chưa đủ căn cứ vẫn qua bộ kiểm xuất bản. Giữ kiểm tra nguồn hiển thị, cặp liền kề, câu trích, ý tác giả và điểm cắt. Không tự thử lại.

### Phát lại và hồi quy

Python 3.13, SQLite tạm, vô hiệu dotenv và chặn mạng khi phát lại. Ca 02 của #353 trên 0029bc3e khớp cả khóa lập kế hoạch và khóa đánh giá. Mã nền chặn `invalid_card`. Sau sửa, phản hồi gốc và bản ghi đã chuẩn hóa cùng cho một `mismatch`, hai trích dẫn khớp nguyên văn, đúng thứ tự và không lộ mã. Giữ nguyên đóng góp của Critic, không tính kết quả này là nghiệm thu mới.

Từ backend, dùng cùng lệnh trên bản nền có bổ sung tệp kiểm thử và bản sửa.

```sh
python -m pytest -q tests/test_gemini_related_source.py tests/test_gemini_decision_sources.py \
  tests/test_critic_source_cards.py tests/test_critic_card_alignment.py tests/test_critic_final_cut.py \
  tests/test_plan_review_constraints.py tests/test_recover_plan_review.py \
  tests/test_gemini_feedback_references.py tests/test_critic_evidence_quotes.py \
  tests/test_critic_optional_advice.py tests/test_completed_critic_failures.py \
  tests/test_critic_scene_count.py tests/test_plan_review_diagnostics.py
```

- Mã nền đạt 475, trượt 11. Sau sửa đạt 486/486, gồm 28 ca mới. Kiểm thêm ngoài bộ pytest với 12 thẻ, đảo đích và thứ tự nhắc tới. Cả 528 cặp dẫn đúng nguồn và 528 biến thể thêm mã lạ đều bị chặn như dự kiến.
- Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build` với 62 nhóm kiểm thử.
- `python -m pytest -q -rs -n 6 --dist worksteal` đạt 11.505, bỏ qua một kiểm thử hợp đồng lịch sử và có bảy cảnh báo. `pnpm test:browser:screenplay-mobile` đạt 62/62 ở 320 và 390 px với fixture cục bộ.
- Chưa nghiệm thu lại trên staging. Giữ billing tắt. Hai lỗi 503 của lượt chạy cũ và điểm trượt v1 của kịch bản thuộc phần kiểm riêng. Nếu lộ mã, gắn sai nguồn hoặc thay đổi lựa chọn tác giả, dừng triển khai và kiểm lại nguồn, nháp và khả năng tiếp tục trước khi phát hành.
