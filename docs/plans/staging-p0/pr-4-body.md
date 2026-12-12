Closes #340

Nối các bước theo mã lượt do backend xác định. Lưu mã ở bản nguồn để mở lại PDF đúng lượt, dùng mã riêng cho từng lần tạo nháp và giữ mã khi tiếp tục. Chỉ xuất metadata đã lọc và mã băm trên luồng này. Không thay prompt hoặc luật kiểm điểm dừng.

- Nhánh `feat/trace-brief-to-pdf-workflow` → `dev`, base `fe12c711c0eb0a235c76b5dc0467f1e912c9cefb`. Tổng 488 dòng.
- Trước sửa, `python -m pytest -q tests/test_workflow_trace.py` có 2 lỗi trên dev. PDF thiếu mã và các bước ngoài Story Plan không nối được. Sau sửa đạt 5/5 gồm tiếp tục, PDF cũ, kiểm điểm dừng trước Writer, ảnh, dữ liệu riêng và đọc lại không tính token. 101/101 ca liên quan đạt sau khi ghi thêm bản dàn cảnh sửa tay.
- Kiểm hồi quy phát hiện công cụ smoke của #339 thiếu tham số khi nạp. Đã khôi phục chữ ký tương thích, kiểm lại 255/255. Backend `python -m pytest -q -rs` đạt 1.148, bỏ qua một kiểm thử lịch sử. Dùng checkout cô lập, SQLite tạm, tắt dotenv.
- Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, mobile 320/390 px đạt 48/48. `bash deploy/staging/smoke.sh` đạt.
- Kiểm thêm SDK Langfuse với bộ nhận OTLP cách ly. Hai lượt hư cấu qua API tới PDF, một thủ công có ảnh, một chạy nền tiếp tục rồi nhận bản. Đúng thứ tự, mã lượt, release, digest từng PDF, không có dấu nhạy cảm. Sau khi bỏ thông báo giao diện trùng, còn 31 và 30 quan sát. Đã kiểm riêng trace Story Plan trên VM ở bản dev trước PR này.
- Xem `deploy/staging/README.md` để kiểm lại sau khi phát hành. Bản nguồn cũ chưa có mã có thể thiếu kết nối. Đối chiếu trace thực với hồ sơ ở #341. Chưa chấm chất lượng kịch bản.
