Closes #574

## Nội dung

- Dùng đúng **Firstframe** trong các nhãn, chỉ dẫn, tên truy cập, tiêu đề và lỗi tiếng Việt lẫn tiếng Anh, gồm Bot, tour, Workspace, demo, bản thử và dataset.
- Chỉ định dạng lại thông báo hệ thống cũ tại nơi hiển thị. Giữ nguyên văn bản tác giả, trích dẫn, tên nhà cung cấp, dữ liệu đã lưu và API.
- Bản sửa độc lập với #570. Không thay đổi cờ bật giao diện tiếng Anh hay luồng tạo nội dung.

## Kiểm chứng

- Trước sửa trên `3846f64`, `pnpm test` sai nhãn làm rõ, `node tests/ui-language.browser.cjs` sai tiêu đề. Cả hai đã qua trên nhánh cập nhật từ `72f7db3`.
- Worktree cách ly, tắt dotenv, SQLite tạm và provider giả. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` thành công, 44 bộ kiểm thử trên nền `5ad7f20` của #578.
- Chrome ở 320, 390, 1440 px. Kiểm bàn phím, viền focus, đổi ngôn ngữ, bảo toàn nội dung và 5 trang ngoài Workspace. Tour đạt 21/21 với mỗi cấu hình. `pnpm test:browser:screenplay-mobile` đạt 52/52 ở 320 và 390 px.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trên 66 tệp. Cộng 468 dòng, gồm 289 dòng thêm và 179 dòng xóa.
