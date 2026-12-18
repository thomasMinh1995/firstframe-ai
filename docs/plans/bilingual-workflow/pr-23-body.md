# Trình đọc và tải bản đã chọn

Closes #567

Giai đoạn 1 · [Công việc 23](giai-doan-1.md) · `feat/bilingual-screenplay-export` → `dev` · nền thực hiện `3eb2c1d60cd2bed237c4cdcd80d5181b5c369346` · sau PR 19, 22 · dự toán 405 dòng.

Dịch tên nút, thiếu thông tin, bản chưa lưu, chưa rõ kết quả, hết hạn mức, tải lại và ảnh lỗi. Giữ ngôn ngữ nội dung, nguồn và byte PDF. Tách riêng việc sửa nhãn in ở PR 41. Phạm vi chính gồm ScreenplayReading.tsx, ScreenplayText.tsx, screenplayExport.ts, Workspace.tsx, api/routes/screenplays.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · screenplay-export.cjs, B · screenplay-selection.browser.cjs, screenplay-export-save-focus.browser.cjs, P · test_screenplay_pdf.py.
- **RED dự kiến** — Bản đọc ở EN vẫn có cảnh báo hoặc nút tải bằng tiếng Việt.
- **GREEN cần đạt** — Đổi giao diện khi đang đọc hoặc tải lỗi giữ lựa chọn và focus. Tải lại đúng ID, không tạo bản chọn thứ hai.
- [x] RED PDF không hợp lệ chưa có mã invalid_pdf. GREEN 21 ca Python cho chọn bản và PDF, `screenplay-export`, `screenplay-selection-contract`, `screenplay-layout-contract` kiểm chặn khi bản đổi sau lưu, tham chiếu ảnh, đúng ID, đọc và tải lại. Không đổi bộ sinh PDF.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +109 / −47. Xem SHA và kiểm tra CI tại PR.
