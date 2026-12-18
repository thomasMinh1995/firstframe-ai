# Tự động hoá kiểm tra chéo hai ngôn ngữ

Closes #595

Giai đoạn 2 · [Công việc 43](giai-doan-2.md) · `feat/bilingual-workflow-regression` → `dev` · nền thực hiện `___` · sau PR 27, 29, 42 · dự toán 465 dòng.

Chạy ma trận hai giao diện và ba lựa chọn, thử nguồn đối ngược, dữ liệu cũ và AI bị ngắt. Kiểm UI tách biệt bằng so số lượt, payload, ngữ cảnh, khoá, bản đã nhận và PDF. Chỉ dùng mô hình giả trong CI. Phạm vi chính gồm tests/writing-language.browser.cjs, backend/tests/ui_workspace_fixture.py, checks.yml, bộ kiểm dữ liệu nền.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · ui-catalog.cjs, B · ui-language.browser.cjs, writing-language.browser.cjs, M, P · test_writing_target.py, test_generated_language.py.
- **RED dự kiến** — Bộ CI hiện có chưa phát hiện nếu cố tình dùng lại response_language cho tiến trình hoặc lấy tiếng nguồn cũ khi viết tiếp.
- **GREEN cần đạt** — Ma trận có thể phát hiện cả hai thay đổi sai, đạt đủ trường hợp không có mạng ngoài hay khoá thật. Giữ suite VI và ma trận phiên bản cũ.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
