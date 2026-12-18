# Tour bảy bước theo tiếng giao diện

Closes #538

Giai đoạn 1 · [Công việc 10](giai-doan-1.md) · `feat/bilingual-onboarding` → `dev` · nền thực hiện `6de8c8f9bf209257f2e466715079315ef315f4d2` · sau PR 08, 09 · dự toán 365 dòng.

Dịch bảy bước, nhãn đích, câu mẫu, tạm dừng, bỏ qua, tiếp tục và lỗi khi chưa có đích. Giữ khoá tiến độ cũ theo ID. Không suy bước từ nội dung nút. Phạm vi chính gồm OnboardingTour.tsx, onboardingState.ts, globals.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · onboarding.cjs, B · onboarding-seven-steps.browser.cjs, onboarding.browser.cjs.
- **RED dự kiến** — Tải lại bằng EN giữa tour hiện câu tiếng Việt hoặc bắt đầu lại từ bước 1.
- **GREEN cần đạt** — Tiếp tục đúng bước và dự án. Nhấn Escape trả focus, nút chỉ chỗ không viết dữ liệu. Không để bộ chọn ngoài vùng modal nhận focus khi tour mở.
- [x] RED tiêu đề tour vẫn là “Dự án mới” trên giao diện Anh. GREEN Chrome xác nhận New project → Story idea, đóng bằng Escape, tổng số lần ghi không đổi. Bộ onboarding.cjs giữ hành vi tạm dừng và phục hồi.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Tổng +124 / −51. Xem SHA và kiểm tra CI tại PR.
