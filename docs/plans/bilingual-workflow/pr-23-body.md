# Trình đọc và tải bản đã chọn

Closes #___

Giai đoạn 1 · [Công việc 23](giai-doan-1.md) · `feat/bilingual-screenplay-export` → `dev` · nền thực hiện `___` · sau PR 19, 22 · dự toán 405 dòng.

Dịch tên nút, thiếu thông tin, bản chưa lưu, chưa rõ kết quả, hết hạn mức, tải lại và ảnh lỗi. Giữ ngôn ngữ nội dung, nguồn và byte PDF. Tách riêng việc sửa nhãn in ở PR 41. Phạm vi chính gồm ScreenplayReading.tsx, ScreenplayText.tsx, screenplayExport.ts, Workspace.tsx, api/routes/screenplays.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · screenplay-export.cjs, B · screenplay-selection.browser.cjs, screenplay-export-save-focus.browser.cjs, P · test_screenplay_pdf.py.
- **RED dự kiến** — Bản đọc ở EN vẫn có cảnh báo hoặc nút tải bằng tiếng Việt.
- **GREEN cần đạt** — Đổi giao diện khi đang đọc hoặc tải lỗi giữ lựa chọn và focus. Tải lại đúng ID, không tạo bản chọn thứ hai.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
