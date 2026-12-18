# Cấp ngôn ngữ giao diện từ đầu trang

Closes #521

Giai đoạn 1 · [Công việc 02](giai-doan-1.md) · `feat/ui-language-provider` → `dev` · nền thực hiện `ca2a5784cfc7fbe1f20ef122311a319e7450a17c` · sau PR 01 · dự toán 405 dòng.

Truyền cùng giá trị đã kiểm tra từ cookie tới SSR, metadata và React. Tạo bộ chọn dùng lại, đặt sau cờ phát hành, không lồng trong form lưu dự án. Kiểm khoá thiếu và đối số sai. Phạm vi chính gồm layout.tsx, language.ts, UiLanguageProvider và từ điển chung.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · ui-language.cjs mới, B · ui-language.browser.cjs mới.
- **RED dự kiến** — Hai trình duyệt chọn khác nhau cùng nhận HTML tiếng Việt. Tải lại mất lựa chọn.
- **GREEN cần đạt** — Cookie vắng hoặc sai về VI, hai phiên độc lập, HTML và lần hiển thị đầu khớp. Đổi tại chỗ không tải lại. Chặn cookie vẫn dùng được trong thẻ.
- [x] RED trên dev e418782 (mã giống ca2a578) thiếu bộ chọn, thấy 0 thay vì 1. GREEN trên Chrome với cờ NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true, hai phiên nhận HTML riêng, đổi tiếng tại chỗ và nhớ lựa chọn khi tải lại. 42 bộ kiểm frontend và 52 ca mobile đạt.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +212 / −17. Xem SHA và kiểm tra CI tại PR.
