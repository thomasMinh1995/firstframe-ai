# Tên Firstframe trên giao diện Việt và Anh

[Issue #574](https://github.com/thomasMinh1995/firstframe-ai/issues/574) · sửa giao diện · `fix/product-copy` → `dev`. SHA đối chứng ban đầu `3846f64f28b256b3925193c9ccbf002392e2b0be`.
Một PR độc lập, dự kiến 395–480 dòng thêm và xóa, giới hạn 499. [Mô tả PR](pr-1-body.md). Đối chiếu khả năng gộp với #570.

## Mục tiêu và phạm vi

1. Dùng đúng “Firstframe” thay từ “AI” trong nội dung do ứng dụng hiển thị, cả tiếng Việt và Anh. Rà nhãn, tiêu đề trình duyệt, thuộc tính hỗ trợ, trạng thái, lỗi, công cụ, demo và bản thử. Tránh lặp tên ở tiêu đề “FirstFrame AI”.
2. Giữ nghĩa của câu, điều kiện sử dụng, cảnh báo và quyền quyết định của người viết. Đồng bộ khóa và bản dịch, kể cả Bot, tour 7 bước và các lựa chọn làm rõ.
3. Chỉ xử lý thông báo hệ thống ở nơi hiển thị. Giữ nguyên bản thảo, lời thoại, trích dẫn, dữ liệu lịch sử, tên kỹ thuật, API và tên FirstFrame vốn đứng riêng.
4. Kiểm hướng dẫn trên “Vải đầu mùa”, thử thao tác bằng bàn phím và màn hình hẹp. Dùng màu sẵn có theo DESIGN.md, đo tương phản và kiểm tràn chữ sau khi tên dài hơn.

## Thứ tự và cách kiểm

- Worktree cách ly, tắt dotenv, API giả lập. Với kiểm thử Workspace dùng SQLite tạm và các provider giả từ `backend/tests/ui_workspace_fixture.py`.
- Trước khi sửa, chạy `pnpm test` và kiểm trình duyệt trên mã nền. Dự kiến thất bại vì còn tên AI trên nhãn và thông báo. Chạy lại cùng kỳ vọng sau sửa. Giữ dữ liệu tác giả có chữ AI để phát hiện thay thế quá phạm vi.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Thử hai cấu hình ngôn ngữ, luồng Bot và tour, lỗi dịch vụ, desktop và mobile 320/390 px. Soát diff với origin/dev. Mở PR nháp, tự review và xác minh mọi check trên SHA mới nhất.

## Kết quả kiểm thử

- Trên `3846f64`, `pnpm test` dừng ở `clarification.cjs` vì nhãn “Gợi ý AI chưa xác nhận”. Với `NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true`, `node tests/ui-language.browser.cjs` nhận tiêu đề “FirstFrame AI” thay vì “Firstframe”.
- Cập nhật nhánh lên `0bd77ae` và `72f7db34482060739f77890b53f165d46ad5de89` để kiểm cả dataset vừa vào dev. Cả hai kiểm thử trên đều qua. Quét 114 tệp TS/TSX bằng trình phân tích TypeScript thấy 193 chuỗi có từ “AI” trong 44 tệp trước sửa, còn 0 sau sửa.
- Chạy đủ chuỗi kiểm frontend, 44 bộ kiểm thử đạt sau khi tích hợp #578. Chrome ở 320, 390 và 1440 px kiểm hai chiều chuyển ngôn ngữ, tiêu đề, Bot và bước 3. Tour 21/21 ở mỗi cấu hình. Kiểm riêng mở bằng Space, Tab tới nút tour, Enter khởi động, Shift+Tab tới Tiếp và Escape đóng, trả focus. Không tràn ngang. Tương phản chữ Bot 15,08∶1, chỉ dẫn 6,80∶1, viền focus 6,47∶1.
- Kiểm trang chủ, công cụ, prototype, demo và dataset trên cùng ba kích thước bằng cả hai ngôn ngữ. Bản ghi thử giữ nguyên “Huy đang học AI.”, lời thoại, “OpenAI” và mã model. Thông báo riêng của bước demo dùng Firstframe. Không ghi dự án khi đọc hướng dẫn.
- Chạy `node tests/<tên>.browser.cjs` cho `ui-language`, `onboarding-seven-steps`, `contextual-guide`, `saved-library`, `feedback-target-reading`, `story-plan-checkpoint-focus`, `clarification-summary-focus`, `first-story-plan-adoption`, `draft-reader-content-first`. Chạy thêm `pnpm test:browser:screenplay-mobile` với SQLite tạm riêng.
- Đối chiếu với `5ad7f20` của #578, giữ cả hai nhóm kiểm thử và đồng bộ nhãn trích trong DESIGN.md. `node tests/ui-language.browser.cjs` ở thư viện nhận “Firstframe · Writing workspace” trong khi kiểm thử vừa bổ sung còn chờ “FirstFrame AI · Writing workspace”. Đã sửa kỳ vọng, giữ nguyên kiểm tra nội dung gốc và chạy lại thành công.
