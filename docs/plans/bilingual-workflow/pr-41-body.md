# Cố định ngôn ngữ ở bản xuất PDF

Closes #593

Giai đoạn 2 · [Công việc 41](giai-doan-2.md) · `fix/frozen-screenplay-pdf-language` → `dev` · nền thực hiện `48c5380bbb40f0cc4cef4dda2eb0180192f3bcc4` · sau PR 23, 30–33, 38 · dự toán 460 dòng.

Lấy `writing_language` từ phiên bản và chốt `document_language` cho lần chọn mới. Xử lý tiêu đề thời lượng, nhãn thiếu ảnh và tên tệp có ảnh. So đúng ID, nội dung, ngôn ngữ và ảnh khi tái dùng. Duy trì quy tắc kết xuất cũ khi thiếu trường. Phạm vi chính gồm api/schemas/projects.py, api/routes/screenplays.py, application/screenplay_pdf.py, ScreenplayReading.tsx, screenplayTypes.ts.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_screenplay_pdf.py, test_screenplay_selection.py, test_duration_handoff.py, F · screenplay-selection-contract.cjs, B · screenplay-selection.browser.cjs.
- **RED dự kiến** — Nguồn auto tiếng Anh ra nhãn thời lượng Việt, hoặc tải lại bản cũ thay đổi theo thiết lập mới.
- **GREEN cần đạt** — PDF mới ghi đúng Target duration hoặc Thời lượng mục tiêu. Tải lại đúng ID giữ byte với cùng dữ liệu ảnh. Bản cũ, thiếu ảnh, bản xen hai tiếng và font lỗi được kiểm riêng. Không gọi AI.
- [x] RED trên 48c5380 có 10 ca backend trượt, chưa có hàm đối chiếu chọn bản ở client. GREEN 66 ca backend gồm 12 ca mới và ba ca QA tạm, thêm 32 ca ma trận API. Chín tệp cũ khớp từng byte. Đọc bốn PDF hai trang VI/EN có và không có ảnh, thử ảnh hỏng. Client cũ và mới đọc API tương ứng. Khi tắt AI thử nghiệm, sửa tay, khôi phục và tải lại trên bản sao SQLite thành công. Đã cập nhật kịch bản trình duyệt theo luồng chọn và tải hiện hành, kiểm cả xung đột và mất phản hồi.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Kiểm thêm writing-language.browser.cjs screenplay-selection.browser.cjs. Tổng +298 / −52. Xem SHA và kiểm tra CI tại PR.
