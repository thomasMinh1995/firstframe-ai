# Tour bảy bước theo tiếng giao diện

Closes #___

Giai đoạn 1 · [Công việc 10](giai-doan-1.md) · `feat/bilingual-onboarding` → `dev` · nền thực hiện `___` · sau PR 08, 09 · dự toán 365 dòng.

Dịch bảy bước, nhãn đích, câu mẫu, tạm dừng, bỏ qua, tiếp tục và lỗi khi chưa có đích. Giữ khoá tiến độ cũ theo ID. Không suy bước từ nội dung nút. Phạm vi chính gồm OnboardingTour.tsx, onboardingState.ts, globals.css.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · onboarding.cjs, B · onboarding-seven-steps.browser.cjs, onboarding.browser.cjs.
- **RED dự kiến** — Tải lại bằng EN giữa tour hiện câu tiếng Việt hoặc bắt đầu lại từ bước 1.
- **GREEN cần đạt** — Tiếp tục đúng bước và dự án. Nhấn Escape trả focus, nút chỉ chỗ không viết dữ liệu. Không để bộ chọn ngoài vùng modal nhận focus khi tour mở.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
