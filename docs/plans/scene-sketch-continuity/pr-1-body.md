Closes #298

Giữ nhân vật hiện diện và mô tả tạo hình ở từng cảnh, từ Dàn cảnh qua Kịch bản đến bản chọn PDF.

## Kiểm chứng

- Dev `5728f17` tái hiện hai lỗi bằng `tests/test_scene_sketch_continuity.py`. Hai hồi quy qua trên bản sửa, kèm ca giữ người im lặng đã duyệt và đổi trang phục theo thời điểm.
- Đã chạy chuỗi typecheck, lint, 34 suite frontend, build và diff check. Fixture Chrome qua 46/46 ca ở 320 px và 390 px trên bản tích hợp.
- Bài kiểm ảnh thật dùng hai phim gia đình với MFLUX local và SQLite tạm.
- Dự toán diff thực tế 221 dòng thêm và xóa.
