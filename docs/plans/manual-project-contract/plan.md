# P0 · PR 01 · Tự viết từ dự án trắng đến PDF qua API

[Issue #951](https://github.com/thomasMinh1995/firstframe-ai/issues/951) · `feat/manual-project-contract` → `dev` · nền `0388888e11ebce664620b9f888a9d96e42a98fa0`.
Dự toán 160–260 dòng gồm kiểm thử và tài liệu. [Thân PR](pr-1-body.md) dùng Refs trong chuỗi P0.

1. Chạy trên SQLite tạm với cấu hình AI tắt và cấu hình Ollama có chặn yêu cầu. Bắt đầu từ dự án trống, không dựng sẵn phân tích hoặc khung từ AI.
2. Tự lưu chất liệu, khung, hai cảnh, hành động và thoại. Mở lại qua ứng dụng mới, kiểm nguồn và nội dung.
3. Chọn bản A, sửa thoại, chọn B. Đọc nội dung PDF của từng bản sau khi mở lại. Bản A phải giữ lời cũ. Không gửi lệnh sinh chữ, hình hoặc chạy nháp tự động.
4. Chạy `python -m pytest -q tests/test_author_first.py` trong backend, sau đó chạy các bộ hồi quy. Đây là đặc tả hành vi đã có nên kỳ vọng xanh ngay trên nền. Kiểm độ nhạy bằng lỗi cố ý trong bản thử cách ly, không đưa lỗi vào PR.

Chỉ kiểm hợp đồng API. Không thay đổi ứng dụng, dữ liệu thật hoặc gọi dịch vụ AI. Khi có lỗi, kiểm tra độc lập nguồn, nội dung và lượt gọi trước khi kết luận. Có thể hoàn tác riêng tệp kiểm thử và tài liệu.
