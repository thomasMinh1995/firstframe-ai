# Cố định ngôn ngữ ở bản xuất PDF

Closes #593

Giai đoạn 2 · [Công việc 41](giai-doan-2.md) · `fix/frozen-screenplay-pdf-language` → `dev` · nền thực hiện `___` · sau PR 23, 30–33, 38 · dự toán 460 dòng.

Lấy `writing_language` từ phiên bản và chốt `document_language` cho lần chọn mới. Xử lý tiêu đề thời lượng, nhãn thiếu ảnh và tên tệp có ảnh. So đúng ID, nội dung, ngôn ngữ và ảnh khi tái dùng. Duy trì quy tắc kết xuất cũ khi thiếu trường. Phạm vi chính gồm api/schemas/projects.py, api/routes/screenplays.py, application/screenplay_pdf.py, ScreenplayReading.tsx, screenplayTypes.ts.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_screenplay_pdf.py, test_screenplay_selection.py, test_duration_handoff.py, F · screenplay-selection-contract.cjs, B · screenplay-selection.browser.cjs.
- **RED dự kiến** — Nguồn auto tiếng Anh ra nhãn thời lượng Việt, hoặc tải lại bản cũ thay đổi theo thiết lập mới.
- **GREEN cần đạt** — PDF mới ghi đúng Target duration hoặc Thời lượng mục tiêu. Tải lại đúng ID giữ byte với cùng dữ liệu ảnh. Bản cũ, thiếu ảnh, bản xen hai tiếng và font lỗi được kiểm riêng. Không gọi AI.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
