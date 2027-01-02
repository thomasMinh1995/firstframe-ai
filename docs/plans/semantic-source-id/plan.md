# PR 11 · Định danh câu nguồn và dẫn chứng bổ trợ

Refs #801. Sau #1023, nhánh fix/semantic-source-id từ dev 78366cf9030bd7e096da9afd550acd668d4facbe.
Dự kiến 230 dòng. Không bật mặc định, không gọi model hay thay đổi bản thảo.

1. Chạy cd backend && python -m pytest -q tests/test_semantic_source_id.py trước và sau sửa.
   Dự kiến đỏ khi thiếu dấu chấm ngoài lời thoại và khi có hai nguồn cùng nêu
   nguyên nhân. Sau sửa cả hai qua, sai ID, lời thoại, thứ tự hoặc nguồn thừa vẫn bị chặn.
2. Dùng ID và nguyên văn, giữ khả năng kiểm phản hồi cũ có câu duy nhất.
   Đổi phiên bản xác minh, không dùng lại bản duyệt cũ. Giữ chặn trước Writer.
3. Chạy semantic, outline, draft, frontend và phát lại 4 mục offline.
   Chỉ R3 đủ căn cứ. Dừng nếu nhận nhầm PASS hoặc cho phép sửa từ nguồn sai.
   Khi đó giữ cờ tắt, revert PR và kiểm lại các ca từ chối.

## Kiểm chứng

- Nền PR cập nhật lên d22f10d38b080e37fb25d703b256d835da7a6072 sau #1020.
  Git xác nhận backend và domains trùng nền đỏ 78366cf9.
- 12 đỏ, 27 xanh trên nền. Sau sửa 39/39 xanh, gồm kiểm câu đảo ngược
  nguyên nhân và giữ nguyên dữ liệu phản hồi. Bộ liên quan đạt 999/999.
- Typecheck, lint, 64 bộ frontend và build đạt trên 78366cf9. Kiểm giao diện
  PDF của nền mới bằng CI. Không sửa frontend trong PR 11.
- Phát lại dữ liệu đã lưu, chặn mạng. R3 đạt khi dùng cả ba câu, R1 và R2
  khớp câu nhưng thiếu căn cứ, R4 chưa đạt. Cả lượt vẫn dừng trước Writer.
  Phiên bản xác minh v4 không dùng lại dấu duyệt v3. Chưa đo với model thật.
