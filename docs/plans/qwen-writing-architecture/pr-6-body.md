# PR 6 · Giữ từng yêu cầu kèm đoạn nguồn

Closes #669

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`feat/author-intent-evidence` → `dev` · Sau khi squash PR 5 · Dự toán +318 / −18 = 336 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `53be3b41f93853ec478e27fd8ddac4fed8bc549e`.

## Phạm vi và điều kiện nhận

**Chỉ lựa chọn của tác giả tạo ràng buộc. Truy được nguồn, phiên bản và phạm vi.**

- Mới `backend/app/application/author_evidence.py`, dùng lại `outline_cuts.author_texts`, `scene_requirements`, `provenance.py` và `api/schemas/provenance.py`.
- Tạo biểu diễn bất biến của mệnh đề, nguồn, vị trí ký tự, phạm vi, người, vật, lời khóa, mức chắc chắn và phiên bản. Đọc ý tưởng, giới hạn, câu trả lời có nội dung và trường tác giả đã xác nhận. Tách ngữ cảnh do AI đề xuất. Chuẩn hóa để so, luôn lấy lại đoạn gốc. Không ghi dữ kiện suy diễn vào dự án.
- **Quay lui** — Bỏ bộ dựng ngữ cảnh V2. Không có bản ghi cần chuyển đổi.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_author_evidence.py tests/test_saved_writing_target.py tests/test_critic_author_choices.py
```

- RED dự kiến — Cùng câu lặp trong ý tưởng và đề xuất AI, nguồn bị đổi sau lưu, dấu tổ hợp, câu hỏi bỏ trống và hai lựa chọn xung đột. Không truy lại đúng vị trí hoặc nhầm đề xuất thành luật.
- GREEN cần đạt — Đoạn trích khớp từng vị trí gốc. Đổi ngôn ngữ giao diện không đổi dữ kiện. Bản cũ thiếu nguồn không được gắn xác nhận giả. Kết quả có thứ tự ổn định, không thêm gọi model, không đổi cấu trúc lưu.
- Trên `53be3b41f`, RED 10 lỗi vì thiếu bộ dựng dữ kiện, 39 ca nền qua. GREEN 49/49 qua cùng lệnh. Kiểm thêm 2.000 chuỗi cảnh ngẫu nhiên có seed 1222 với Unicode NFC/NFD, emoji, trích dẫn và lặp câu đều lấy lại đúng đoạn gốc. Ruff qua cả hai tệp Python.
- Đã chạy mục 5 của [kế hoạch](plan.md) với SQLite, dataset và provider giả cách ly, dotenv tắt. Toàn backend 5.171 qua, 1 bỏ qua, 7 cảnh báo. Frontend qua typecheck, lint, 47 suite, build và diff. Browser qua 320/390/1440 px, bàn phím, focus, lưu chậm, tách ngôn ngữ và tắt bộ chọn.
- Diff +461 / −3 = 464 dòng tính cả mẫu này. Đối chiếu lại trên GitHub trước squash.
- SHA nhánh, review, CI và kết quả squash được ghi ở PR và bảng theo dõi sau khi GitHub cấp mã.
