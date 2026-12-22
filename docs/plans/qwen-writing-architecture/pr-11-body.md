# PR 11 · Giữ ràng buộc qua mọi đường viết cảnh

Closes #674

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/validate-scene-against-source` → `dev` · Sau khi squash PR 10 · Dự toán +347 / −64 = 411 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `d7bc8426bcdc5462059bba4f9b2ff4a1968443ef`. Liên quan [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) về thời lượng và diễn biến.

## Phạm vi và điều kiện nhận

**Giữ người nói, chuyển vật và điểm cắt sau rút ngữ cảnh, ghép cảnh và nhận bản.**

- `backend/app/application/screenplay_writing.py`, `screenplay_context.py`, `screenplay_composition.py` và `adoption_language.py`.
- Dựa trên đúng source_outline và phiên bản kịch bản. Truyền yêu cầu gốc tới đường viết thường, đường rút ngữ cảnh, có thời lượng và đường ghép khác nhau của 7B. Dùng lại kiểm điểm cắt và _check_written trước khi cho xem, kiểm lại phần AI không đổi khi nhận. Không tự bỏ nguồn để gửi vừa giới hạn.
- Kiểm hồi quy lỗi cấm thoại mọi cảnh của Qwen 2.5 7B. Dùng OllamaProvider với HTTP giả để kiểm schema trong chỉ dẫn và `format`, câu tự do sửa được và cảnh im lặng. Kiểm riêng thứ tự đối đáp, tên tách bằng “và” hoặc “and”, nhận cả nháp và đổi ID khối.
- **Quay lui** — Tắt V2 cho lệnh mới, không áp phương án đã cũ. Đọc, khôi phục và xuất đúng bản đã chọn.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_intent_screenplay.py tests/test_bilingual_screenplay_writer.py tests/test_screenplay_composition.py tests/test_screenplay_context.py tests/test_multiscene_writing.py
```

- RED dự kiến — Rút ngữ cảnh làm mất điều cấm, ghép cảnh đổi người nói hoặc nhân đôi vật, đổi bản nguồn sau xem trước. Kiểm riêng yêu cầu quá dài và nguồn không đủ căn cứ.
- GREEN cần đạt — Cả bốn đường giữ nguồn và phạm vi. Chặn trước gửi nếu không đủ chỗ. Đổi cảnh không áp kết quả vào cảnh mới. Không đè văn bản tác giả. Kiểm tiếp tục nháp, bản cũ và đường 7B thật qua metadata giả.
- Trên `d7bc8426b`, RED 57 ca thất bại, 166 qua. GREEN 223/223 qua. Với 96 phản hồi giả lập qua Ollama 7B, V2 giảm từ 40 lượt chặn nhầm và 8 lượt lọt lỗi về 0 ở cả hai nhóm. Có 40 câu sửa được, 16 trường hợp buộc im lặng và 16 trường hợp buộc có thoại. V1 giữ nguyên. Không gọi model thật hay chấm lại G2. Kiểm thêm 484 ca kết hợp và 42 ca API, gồm nhận nháp, hoàn tác, tắt cờ và PDF.
- Đã chạy mục 5 của [kế hoạch](plan.md) với SQLite, dataset và provider giả cách ly, dotenv tắt. Toàn backend 5.541 qua, 1 bỏ qua, 7 cảnh báo. Frontend qua typecheck, lint, 47 suite, build và diff. Browser qua 320/390/1440 px, bàn phím, focus, lưu chậm, tách ngôn ngữ và tắt bộ chọn.
- Diff +454 / −45 = 499 dòng tính cả mẫu này. Đối chiếu lại trên GitHub trước squash.
- SHA nhánh, review, CI và kết quả squash được ghi ở PR và bảng theo dõi sau khi GitHub cấp mã.
