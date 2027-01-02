Refs #22

## Tự chuyển khi thực hành cùng Mực

`feat/muc-auto-advance` → `dev` từ `36ee4bdb6f1c58c0bb98461a55a62abfb99506dd`. Dự toán 280–440 dòng. Chỉ áp dụng cho bản thử Workspace staging. Chưa mở G8a. Giữ #22 mở để nghiệm thu.

FirstFrame xác nhận thao tác thật trong phiên. Mực chuyển sang bước kế tiếp. Bước Lưu dùng thanh tiến độ để tác giả có thể viết tiếp. Giữ đường xem thủ công và quyền thoát.

Chạy `node tests/muc-auto.browser.cjs` với Playwright. Trước sửa cần bấm Tiếp tục hướng dẫn. Sau sửa phải tự chuyển khi có kết quả đúng, giữ nguyên khi lỗi, hủy, phản hồi cũ hay chưa sửa. Kiểm thêm Mực, tour, mobile và toàn bộ frontend theo plan.
