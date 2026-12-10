# SEC-07 · Cách ly MFLUX và chẩn đoán ảnh

- Issue [#273](https://github.com/thomasMinh1995/firstframe-ai/issues/273).
- Nhánh `fix/sketch-diagnostic-isolation`, base `dev`, SHA `7746763bd5a0d56b8cf24e632f46a0acad0ed703`.
- Đã cập nhật rebase lên `dev` tại `666339831452bd7b374f5f137c391afa2b167e6a` và chạy lại nhóm ảnh/PDF, toàn bộ backend và frontend với cùng kết quả.
- Dự toán 125–230 dòng thêm và xóa. Áp dụng khi dùng MFLUX. Độc lập với PR nâng Pillow.

## Nghiệm thu

- Tiến trình ảnh dùng Python và bộ nhớ đệm offline đã chỉ định. Giới hạn môi trường con và bỏ stdout/stderr của MFLUX.
- Trạng thái lỗi vẫn phân biệt cấu hình, timeout và lỗi tạo ảnh. Dữ liệu ghi mới và phản hồi dự án chỉ chứa mã chẩn đoán đã biết. Chuẩn hóa lượt cũ khi đọc.
- Lượt thành công vẫn tạo PNG hợp lệ, timeout vẫn dừng tiến trình con, và ảnh đã giữ còn đọc được.

## Kiểm chứng

- Trên baseline chạy `test_provider_offline_process_and_timeout`, `test_failure_keeps_previous_image_and_manual_work` và `test_legacy_diagnostic_is_normalized_when_read` trong `tests/test_scene_sketches.py`. Kỳ vọng RED do môi trường con chứa biến giả ngoài danh sách và API còn trả chẩn đoán dạng văn bản.
- Chạy lại với worker giả, ảnh thử và SQLite tạm, dotenv tắt. Chạy toàn bộ backend và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend.
- Tự review diff và chờ bốn check CI trên đúng head.

Trên baseline, bốn ca RED xác nhận MFLUX nhận biến giả ngoài danh sách và API còn trả nội dung chẩn đoán thô cho lượt mới hoặc cũ. Sau sửa, 46 ca ảnh và PDF xanh. Backend có 963 ca đạt và 1 skipped. Chuỗi frontend xanh với 31 suite.
