## Dùng đúng thẻ nguồn và phân biệt lời kể với thoại

Refs #356 · `fix/ground-critic-in-exact-cards-and-author-intent` → dev · Nền ___ · Dự toán 360 dòng.

Tái hiện trích nhầm thẻ con, lời kể bị coi là lời xưng hô, bỏ sót tiết lộ. Đối chiếu nhãn, nội dung và thẻ nguồn trên hai bộ BK-07 mới, giữ câu hỏi còn mở và lựa chọn không bắt buộc.

- `python -B -m pytest -q tests/test_critic_card_alignment.py` · Đỏ ___ · Xanh ___.
- Kiểm hồi quy, đối chứng và môi trường cách ly ___
- Frontend, mobile, diff và số dòng ___
- Phiếu đóng khi đủ nghiệm thu `Closes #356`.
