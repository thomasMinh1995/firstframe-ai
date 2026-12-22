# PR 7 · Kiểm im lặng, nguyên văn và người nói

Closes #670

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/dialogue-scope-and-speaker` → `dev` · Sau khi squash PR 6 · Dự toán +299 / −58 = 357 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `9b25b10d25e4b104584f96616d59edf37249b480`. Liên quan [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) về điểm dừng của cảnh.

## Phạm vi và điều kiện nhận

**Dấu phẩy và dấu chấm cho kết quả như nhau. Không áp lệnh cấm sang cảnh khác.**

- `backend/app/application/bilingual_continuity.py`, `author_evidence.py` và phần đối chiếu của `screenplay_writing._check_written`.
- Phân tách vế sau dấu phẩy khi cùng mệnh đề có cấm thoại rõ. Giữ phạm vi cảnh, phủ định, điều kiện và nguyên văn trước khi chia. Gắn lời đã khóa với người nói và cảnh từ cả đề gốc và dàn cảnh. Cùng quy tắc trên cảnh mới và khối sửa, phân biệt tiêu đề với lời nói.
- **Quay lui** — Cô lập luật mới nếu báo nhầm. Giữ nguyên khóa và kiểm người nói đã có, không bỏ bộ kiểm để qua G2.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_speech_scope.py tests/test_bilingual_continuity.py tests/test_bilingual_screenplay_writer.py tests/test_critic_dialogue_evidence.py
```

- RED dự kiến — Chạy cặp im lặng chỉ khác dấu phẩy với dấu chấm ở VI và EN. Chèn lời thoại, đổi vai, đổi dấu câu khóa, biến thoại thành hành động. Kiểm thêm điều kiện giả định, câu hỏi, trích lời và cảnh kế tiếp.
- GREEN cần đạt — Cặp tương đương trùng kết luận. Chặn đủ fixture vi phạm, không chặn ca tùy chọn hoặc cảnh khác. Phát lại riêng 5 đầu ra chẩn đoán cũ nếu có quyền đọc, mục tiêu chặn 5/5. Ghi rõ nếu chỉ có fixture tương đương, không đưa H vào prompt.
- Trên `9b25b10d2`, RED 36 ca thất bại, gồm 33 lỗi bỏ lọt, 1 báo nhầm và 2 chỗ thiếu tham số truyền cấu hình hoặc chỉ dẫn, 181 ca qua. GREEN 217/217 qua. Chặn 5/5 tình huống mô phỏng với cả hai dấu câu. Chưa tìm được 5 đầu ra gốc nên chưa phát lại. Kiểm riêng 175 ca gồm sửa khối từ góp ý, tách chỉ dẫn tác giả khỏi lời Critic và kiểm cấu hình V2. Lượt mobile đầu có hai timeout ở 390 px, chạy lại nguyên bộ qua 56/56.
- Đã chạy mục 5 của [kế hoạch](plan.md) với SQLite, dataset và provider giả cách ly, dotenv tắt. Toàn backend 5.271 qua, 1 bỏ qua, 7 cảnh báo. Frontend qua typecheck, lint, 47 suite, build và diff. Browser qua 320/390/1440 px, bàn phím, focus, lưu chậm, tách ngôn ngữ và tắt bộ chọn.
- Diff +425 / −26 = 451 dòng tính cả mẫu này. Đối chiếu lại trên GitHub trước squash.
- SHA nhánh, review, CI và kết quả squash được ghi ở PR và bảng theo dõi sau khi GitHub cấp mã.
