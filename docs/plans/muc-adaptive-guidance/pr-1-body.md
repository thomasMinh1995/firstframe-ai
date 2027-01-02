Refs #22

## Bản thử Mực trên staging

`feat/muc-staging-tour` → `dev` từ `bd9777fdcb12b3798aedd3e5854f97989b528bc0`. Dự toán 330–450 dòng, gồm kiểm thử và tài liệu. Giữ #22 mở để nghiệm thu tour.

- Bật mặc định trong Workspace của bản dựng staging. Bấm Mực để dùng Hướng dẫn, tour 7 bước và mẫu Vải đầu mùa. Ẩn, hiện và đặt lại vị trí trong Hướng dẫn.
- Kéo bằng chuột hoặc chạm, di chuyển bằng phím mũi tên. Chỉ lưu tùy chọn và vị trí trên trình duyệt. Giữ đường vào cũ và dữ liệu tác giả.
- Chưa mở G8a, chưa thêm dịch vụ AI. Kiểm sau merge bằng bản staging, không tạo dự án thật.

Chạy `node tests/muc.browser.cjs` với Playwright và frontend local dựng bằng `NEXT_PUBLIC_MUC_TRIAL=true`. Trước thay đổi thiếu nút Mực, sau thay đổi đạt ở 320, 390, 1440 px. Dùng `--disabled` với bản thường. Kiểm tour, bàn phím, cảm ứng, hồi quy mobile và chuỗi kiểm frontend theo plan.
