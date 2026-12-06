# Fix · Tải lại đúng dự án và cảnh đang viết

- Mục P1 của đợt rà soát Workspace sau PR #207. Theo dõi tại [issue #208](https://github.com/thomasMinh1995/firstframe-ai/issues/208).
- Nhánh `fix/workspace-project-reload` từ `origin/dev` tại `4d6ffe336bbf2e2db5052428fcbcd7d97660b7a7`. Một PR độc lập vào `dev`, dự kiến 90–150 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Mở dự án A từ liên kết trực tiếp, chọn cảnh, đổi sang B và mở cảnh của B. Tải lại giữ B, bước **Viết & sửa** và đúng cảnh trong vùng nhìn thấy. Khi quay lại A, mở lại cảnh riêng của A.
2. Đổi ID trong URL sau khi thao tác chọn hoặc tạo dự án thành công. Giữ các tham số khác và phần neo. Tải lại dự án mới giữ đúng dự án. Nếu mở dự án thất bại, giữ dự án và URL hiện hành.
3. Giữ hành vi ghi nhớ bước và cảnh theo từng dự án và kịch bản của PR #201. Giữ liên kết trực tiếp từ **Bản đã lưu** và quá trình lưu trước khi đổi dự án. Đồng bộ URL không gửi lần ghi hay yêu cầu AI.

## Trình tự và cách kiểm

1. Mở rộng `node tests/resume-screenplay-scene.browser.cjs`, đã chạy trong job browser qua suite context. Dùng Chrome và fixture QA cục bộ với SQLite riêng. Ca mới đổi A sang B từ URL của A rồi tải lại ở 320×900, 390×900 và 1440×900. RED khi ID dự án sau tải lại là A.
2. Cập nhật URL ở luồng dùng bộ chọn hoặc tạo dự án thành công. Tái dùng cơ chế khôi phục cảnh hiện có.
3. GREEN với cùng ca. Kiểm tải lại sau khi tạo, lỗi mở dự án, giữ bước Đọc & xuất, liên kết Bản đã lưu và cảnh của từng dự án.
4. Chạy suite context, Bản đã lưu và mobile với fixture tạm. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu diff toàn PR trước khi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `4d6ffe3` trên cả ba độ rộng với `node tests/resume-screenplay-scene.browser.cjs`. Kiểm tra ID dự án ngay sau tải lại nhận A thay vì B (`Reload after switching must keep the newly selected project`).
- GREEN với cùng kỳ vọng, Chrome và SQLite tạm ở cả ba độ rộng. Đổi và tạo dự án đều cập nhật ID trước khi tải lại. Ca cũng xác nhận cảnh riêng từng dự án, mở dự án thất bại giữ URL, liên kết Bản đã lưu giữ đúng dự án và điều hướng không phát sinh ghi hay tạo nội dung.
- Suite context, Bản đã lưu, hướng dẫn dự án mới và 46/46 ca mobile đều qua. Typecheck, lint, 31 bộ test frontend, build production và kiểm tra khoảng trắng trong diff đều qua.
