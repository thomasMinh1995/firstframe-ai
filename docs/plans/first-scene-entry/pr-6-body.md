Refs #989

## Viết cảnh đầu

- Từ Chất liệu, nhập diễn tiến và tên phim tùy chọn. Dùng hàng đợi tự lưu, không thay tên dự án. Cho duyệt tên trên PDF trước khi lưu cảnh với tiêu đề trống. Khi máy chủ đã xác nhận, nhập tiêu đề riêng và tiếp tục chỉnh sửa.
- Dùng nguồn của dàn cảnh đã chọn hoặc khung hiện hành. Không ghi ngược diễn tiến vào khung sau khi tạo cảnh. Nếu mất phản hồi tạo dàn cảnh, đọc lại và kiểm tra nguồn trước khi ghi. Không gửi lại POST tự động.
- Nhánh `feat/first-scene-entry` tách từ `dev` tại `44709ad0cec777279bbd6ae4d751cfb1b79208ed`. Kiểm độc lập với PR 03 và 05. Giữ issue để nghiệm thu chung. PR 07 sẽ nối tới trình viết và tùy chọn chép hành động.

## Kiểm thử

- Đỏ tại `44709ad0` trên Chrome 1440 px. Ca `viet-canh-dau` không tìm thấy nút **Viết cảnh đầu** sau khi nhập ý tưởng.
- Trong backend chạy `python -m pytest -q tests/test_screenplay_pdf.py tests/test_projects.py tests/test_scene_outline.py tests/test_screenplays.py`. X03 kiểm metadata và từng dòng PDF trước và sau khi đổi tên khung bằng pypdf. Dùng SQLite tạm, tắt dotenv và dùng provider giả.
- Trong frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chạy bộ `screenplay-mobile.browser.cjs` với `ui_workspace_fixture.py` và Chrome. Cổng QA riêng 3036 và 8036 do cổng mặc định đang có phiên khác.
- Nếu phát hiện mất chữ, sai tên phim hoặc trùng cảnh, dừng ghi. Mở bản sao trên mã trước thay đổi, so ID, nội dung và PDF đã chọn. Không cần migration.
