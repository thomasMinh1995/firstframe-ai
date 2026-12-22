# PR 11 · Giữ ràng buộc qua mọi đường viết cảnh

Closes #674

`fix/validate-scene-against-source` → `dev` sau PR 10 · Nền `660eed99ad1a3c3b1cc5735c47e9256755315bbd` · [Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md) · Liên quan [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297).

Giữ người nói, chuyển vật và điểm cắt ở đường viết thường, rút ngữ cảnh, có thời lượng và ghép cảnh 7B. Đối chiếu đúng bản nguồn trước khi gửi, xem và nhận. Kiểm lại phần AI không đổi cả khi nhận nháp hoặc đổi ID khối. Giữ nguyên sửa tay. Nếu nguồn quá dài thì dừng trước khi gửi.
Kiểm hồi quy Qwen 2.5 7B qua OllamaProvider với HTTP giả. So schema trong chỉ dẫn và `format`, câu tự do sửa được, cảnh im lặng, thứ tự đối đáp và tên nối bằng “và” hoặc “and”.
Để quay lui, tắt V2 cho lệnh mới. Không áp phương án cũ vào bản đã thay đổi. Kiểm đọc, khôi phục và xuất đúng bản đã chọn.

**Kiểm thử** · Ở `backend/`, chạy cùng tệp kiểm trên nền và bản sửa bằng `python -m pytest -q tests/test_intent_screenplay.py tests/test_bilingual_screenplay_writer.py tests/test_screenplay_composition.py tests/test_screenplay_context.py tests/test_multiscene_writing.py`.

- Trên `660eed99a`, RED 65 ca thất bại, 168 qua. GREEN 233/233 qua. Với 96 phản hồi giả lập qua Ollama 7B, V2 giảm từ 40 lượt chặn nhầm và 8 lượt lọt lỗi về 0 ở cả hai nhóm. Có 40 câu sửa được, 16 trường hợp buộc im lặng và 16 trường hợp buộc có thoại. V1 giữ nguyên trên bộ thử. Chưa gọi model thật hoặc chấm lại G2. Sau #688, #689, #695, #697 và #699, kiểm thêm 535 ca kết hợp, 276 ca về tên nhân vật, 42 ca API, 20 ca sửa cảnh và 6 ca tiếp tục nháp trên hai cấu hình, 16 ca SI-03 và 5 luồng tiến độ.
- Đã chạy mục 5 của [kế hoạch](plan.md) với SQLite, dataset và provider giả cách ly, dotenv tắt. Toàn backend 5.559 qua, 1 bỏ qua, 7 cảnh báo. Frontend qua typecheck, lint, 48 bộ kiểm thử, build và diff. Browser qua 320/390/1440 px, bàn phím, focus, lưu chậm, tách ngôn ngữ và tắt bộ chọn.
- Diff +446 / −53 = 499 dòng tính cả mẫu này. Xem [diff trên GitHub](https://github.com/thomasMinh1995/firstframe-ai/pull/690/files).
- Theo dõi [review và SHA squash](https://github.com/thomasMinh1995/firstframe-ai/pull/690) cùng [CI](https://github.com/thomasMinh1995/firstframe-ai/pull/690/checks) trên đúng bản cập nhật.
