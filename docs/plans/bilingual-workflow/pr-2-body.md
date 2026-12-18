# Cấp ngôn ngữ giao diện từ đầu trang

Closes #___

Giai đoạn 1 · [Công việc 02](giai-doan-1.md) · `feat/ui-language-provider` → `dev` · nền thực hiện `___` · sau PR 01 · dự toán 405 dòng.

Truyền cùng giá trị đã kiểm tra từ cookie tới SSR, metadata và React. Tạo bộ chọn dùng lại, đặt sau cờ phát hành, không lồng trong form lưu dự án. Kiểm khoá thiếu và đối số sai. Phạm vi chính gồm layout.tsx, language.ts, UiLanguageProvider và từ điển chung.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · ui-language.cjs mới, B · ui-language.browser.cjs mới.
- **RED dự kiến** — Hai trình duyệt chọn khác nhau cùng nhận HTML tiếng Việt. Tải lại mất lựa chọn.
- **GREEN cần đạt** — Cookie vắng hoặc sai về VI, hai phiên độc lập, HTML và lần hiển thị đầu khớp. Đổi tại chỗ không tải lại. Chặn cookie vẫn dùng được trong thẻ.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
