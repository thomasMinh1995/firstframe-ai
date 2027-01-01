# PR 7 · Chứng cứ cho từng PASS trước Writer

**Tích hợp #1004 · `6eb05fb0`** · [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53127010575) đạt. Giữ cờ tắt khi [nghiệm thu G0](../verify-story-to-pdf-p0/next-p0.md#g0-repair-1003). Đánh giá độc lập cho #801 trước quyết định bật.

Sau squash #999, fix/semantic-pass-evidence từ dev 95ff2385ebaa47b3bf9e236c67e652e84dc8330f.
Refs #801. Một PR dự kiến 430 dòng. Không đổi mặc định, không gọi AI hoặc triển khai.
Tách bối cảnh, hành động có thứ tự, điểm dừng và trạng thái kéo dài. Câu nguồn có ID.
Thiếu bằng chứng phải dừng trước Writer dù không có quyết định cục bộ. Không tự sửa.
Đổi phiên bản prompt, schema và dấu xác minh bản lưu. Không dùng bản duyệt cũ.
Kiểm từ backend bằng python -m pytest -q tests/test_semantic_pass_evidence.py.
Trước sửa phải tái hiện 5 PASS sai, sau sửa phải chặn cả 5 và giữ ca đúng.
Chạy thêm semantic, outline, handoff, draft, chuỗi frontend và CI. Phát lại dữ liệu cục bộ.
Nếu chặn nhầm, giữ cờ tắt, đối chiếu bản gốc và chạy lại test trước khi cân nhắc bật.

## Kiểm chứng

- Trên SHA nền, 20 ca thiếu căn cứ và 4 ca thiếu kiểm ID thất bại, một đối chứng qua.
  Fixture chỉ gửi thêm ID sau khi schema hỗ trợ. Phát lại B với 5 cách thay dẫn chứng đều ra ready.
- Sau sửa, 44 ca qua. Dùng cùng câu chính, bổ sung danh sách ID rỗng để mô phỏng B theo schema mới.
  Cả bản gốc và 5 biến thể dừng ở UNCERTAIN. Kiểm từng mục độc lập cũng chưa đủ căn cứ.
  Bổ sung đúng câu nêu nguyên nhân cho mục dừng tay thì mục đó qua. Không sửa bản lưu.
- Phần JSON đầu vào của review tăng từ 1.841 lên 3.750 ký tự trong ca này. Chưa đo token.
  Quy tắc theo mẫu có thể chặn diễn đạt tương đương hoặc lời thoại dùng tên gọi khác.
  Cần đo chặn nhầm, bỏ lọt và chi phí trên tập độc lập trước quyết định bật.
