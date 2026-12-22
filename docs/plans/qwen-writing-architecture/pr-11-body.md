# PR 11 · Giữ ràng buộc qua mọi đường viết cảnh

Closes #674

`fix/validate-scene-against-source` → `dev` sau PR 10 · Nền `31ba4759c38b728dbf1407c1bb0c262f8c5c943d` · [Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md) · Liên quan [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297).

Giữ người nói, chuyển vật và điểm cắt ở đường viết thường, rút ngữ cảnh, có thời lượng và ghép cảnh 7B. Đối chiếu đúng bản nguồn trước khi gửi, xem và nhận. Kiểm lại phần AI không đổi cả khi nhận nháp hoặc đổi ID khối. Giữ nguyên sửa tay. Nếu nguồn quá dài thì dừng trước khi gửi.
Kiểm hồi quy Qwen 2.5 7B qua OllamaProvider với HTTP giả. So schema trong chỉ dẫn và `format`, câu tự do sửa được, cảnh im lặng, thứ tự đối đáp và tên nối bằng “và” hoặc “and”.
Để quay lui, tắt V2 cho lệnh mới. Không áp phương án cũ vào bản đã thay đổi. Kiểm đọc, khôi phục và xuất đúng bản đã chọn.

**Kiểm thử** · Ở `backend/`, chạy cùng tệp kiểm trên nền và bản sửa bằng `python -m pytest -q tests/test_intent_screenplay.py tests/test_bilingual_screenplay_writer.py tests/test_screenplay_composition.py tests/test_screenplay_context.py tests/test_multiscene_writing.py`.

- Nền 31ba4759c có 65 ca thất bại, 168 qua. Bản đầu 72dc33c còn 8 ca thất bại khi tên nối bằng “và” hoặc “and”. Bản sửa qua 233/233 ca riêng.
- Qua 532 ca kết hợp, 42 ca API, 276 ca về tên nhân vật, 48 bộ frontend và 16 ca trình duyệt SI-03 với 5 luồng hiển thị tiến độ. Dùng SQLite và phản hồi HTTP tạm, cờ mặc định giữ nguyên.
- Diff +446 / −53 = 499 dòng, gồm tài liệu và kiểm thử.
- Tiếp tục đối chiếu với thay đổi ở #697 trên [PR #690](https://github.com/thomasMinh1995/firstframe-ai/pull/690).
