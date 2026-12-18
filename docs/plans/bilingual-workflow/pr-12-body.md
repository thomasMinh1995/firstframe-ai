# Khung truyện, lưu tạm và nhận bản

Closes #542

Giai đoạn 1 · [Công việc 12](giai-doan-1.md) · `feat/bilingual-story-plan` → `dev` · nền thực hiện `583d39c80c6d94a69b59e30999204efa4353a78d` · sau PR 05, 08, 09 · dự toán 435 dòng.

Dịch mốc truyện, bản đang dùng, bản đề xuất, đang góp ý, chưa có góp ý hợp lệ và lịch sử. Giữ nguyên tên mục trong dữ liệu, khoảng trắng, chỉ số mốc và lựa chọn tác giả. Phạm vi chính gồm StoryPlanEditor.tsx, PlanCheckpointReader.tsx, storyLabels.ts, Workspace.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · story-editor.cjs, B · story-plan-checkpoint-focus.browser.cjs, first-story-plan-adoption.browser.cjs.
- **RED dự kiến** — Đổi tiếng khi vừa có khung tạm làm sai nhãn hoặc chọn sai mốc.
- **GREEN cần đạt** — Giữ vùng đọc, ID checkpoint, cặp trước/sau và khả năng nhận bản. Không tự nhận khi có kết quả muộn.
- [x] RED ở `story-editor.cjs` với tiêu đề Working title trong UI Anh. GREEN đọc Story plan và checkpoint theo ngôn ngữ giao diện. Các đoạn, tiêu đề tác giả, chỉ số card và thứ tự chỉnh sửa giữ nguyên.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +147 / −61. Xem SHA và kiểm tra CI tại PR.
