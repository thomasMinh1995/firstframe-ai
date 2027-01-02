# PR 12 · Vai nhân vật, thao tác chung và trạng thái qua cảnh

Refs #801. Nhánh fix/semantic-shared-action, dev bd9777fdcb12b3798aedd3e5854f97989b528bc0 sau squash #1025.
Khoảng 280 dòng. Không đổi mặc định, không gọi model và không tự sửa dàn cảnh.

1. cd backend && python -m pytest -q tests/test_semantic_shared_action.py trước và sau sửa. Dự kiến đỏ ở câu kết
   đúng vai có nguồn vị trí và hai hành động đúng người, vật, thứ tự.
2. Chỉ dùng quan hệ do tác giả xác lập. Giữ chặn khi thiếu nguồn, vật đã đổi
   vị trí hoặc sai người, thao tác, lời thoại, thứ tự. Không phân loại lại brief.
3. Phát lại ngoại tuyến. Kỳ vọng R1, R2 gốc chưa đủ, R2 với nguồn vị trí
   thay cho nguồn sai đạt, R3 và R4 đạt. Toàn lượt dừng trước Writer.
4. Kiểm semantic, outline, draft, Critic và frontend. Nếu có PASS sai hoặc
   phát sinh lần gọi, dừng, giữ cờ tắt và hoàn tác PR rồi kiểm lại đối chứng.

## Kết quả ngoại tuyến trên bd9777fd

- Bộ đầu 4 đỏ, 47 xanh. Bổ sung ca xưng hô và phủ định khi phát lại.
  Bộ cuối trên nền 6 đỏ, 53 xanh. Sau sửa đạt 59/59. Bộ liên quan đạt
  1809/1809, gồm các đối chứng Critic và Semantic Review.
- R1 và R2 gốc chưa đủ nguồn. R3 và R4 qua. Đổi riêng dẫn chứng bổ trợ
  R2 trong bộ nhớ sang nguồn vị trí thì R2, R3, R4 cùng đạt. Không tự thêm
  nguồn vào bản gốc. Hai khóa tạo cảnh khớp, khóa duyệt khác pilot trước PR 11.
- Chỉ xét cặp được nêu trong ý tưởng và xác nhận ở ràng buộc hoặc câu trả lời,
  có mặt trong cảnh. Phạm vi phối hợp là thao tác gỡ vải và kéo thử khóa.
  Đổi phiên bản kiểm chứng sang v5, không dùng lại xác nhận cũ.
- Frontend qua typecheck, lint, 64 bộ test và build. Chưa đo với model thật.
