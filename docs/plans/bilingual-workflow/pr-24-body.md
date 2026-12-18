# Công cụ, demo và prototype

Closes #569

Giai đoạn 1 · [Công việc 24](giai-doan-1.md) · `feat/bilingual-tools-demo` → `dev` · nền thực hiện `8352e508ac6c302729ca2c8e1bfeff545651e8b3` · sau PR 07, 13, 23 · dự toán 460 dòng.

Dịch vỏ màn nội bộ, trạng thái, trợ năng và nội dung hướng dẫn tĩnh. Phân biệt kịch bản demo đã ghi và nội dung mẫu được biên tập. Giữ quyền xem nội bộ và không biến mở demo thành lệnh tạo mới. Phạm vi chính gồm tools/page.tsx, demo/page.tsx, prototype/page.tsx, demoApi.ts, apiClient.ts, StoryFlowVisualization.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · ui-catalog.cjs mới, B · ui-tools.browser.cjs mới.
- **RED dự kiến** — Đi từ Workspace EN sang Công cụ gặp nhãn Việt cố định hoặc sai quyền.
- **GREEN cần đạt** — Local và quản trị xem đúng ngôn ngữ, người thường vẫn chịu kiểm tra quyền. Dữ liệu demo cũ giữ nguyên.
- [x] RED `/tools` ở phiên Anh vẫn có tiêu đề Công cụ. GREEN Chrome 320, 390, 1440 px chuyển sang Tools, nhập Bến xe {0} rồi đổi về VI trong prototype, giữ nguyên nội dung và dữ liệu mẫu. Demo phát lại giữ nguyên dữ liệu đã ghi.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +267 / −99. Xem SHA và kiểm tra CI tại PR.
