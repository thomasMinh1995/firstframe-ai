# Trạng thái tạo nháp và khôi phục

Closes #560

Giai đoạn 1 · [Công việc 20](giai-doan-1.md) · `feat/bilingual-draft-status` → `dev` · nền thực hiện `2945595b0af9ae4b99b7fe20cabb02a8dc4fd9fe` · sau PR 03–05, 08 · dự toán 455 dòng.

Dịch bằng mã bước và lý do tiếp tục. Trả mã cho review_error, chặn cấu hình, chưa rõ lần gửi, 429/503, active_draft_run. Không đổi đối tượng run lưu hoặc lần gửi AI. Phạm vi chính gồm draftRunsApi.ts, draftRunPolling.ts, draftWorkflowState.ts, DraftWorkflow.tsx, api/routes/draft_runs.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · draft-workflow.cjs, draft-run-start.cjs, P · test_draft_progress.py, test_draft_runs.py.
- **RED dự kiến** — Đổi tiếng lúc polling làm mất bước hoặc hiện lỗi thô của backend.
- **GREEN cần đạt** — Mọi trạng thái có nhãn, phát hiện đúng lượt đang chạy, giữ lịch kiểm tra, không gửi trùng và không hiển thị dữ liệu nội bộ.
- [x] RED `draft-workflow.cjs` ghi trạng thái đã lưu bằng tiếng Việt trong UI Anh và `test_draft_outline_status.py` thiếu review_error_code. GREEN 66 ca Python cùng bốn bộ test frontend cho bước, đổi trạng thái, 429, 503, giới hạn, phục hồi 409 và thao tác chỉ nhận đúng phiên bản. Lắng nghe PUT trước khi nhập thời lượng để không bỏ lỡ sự kiện lưu khi máy bận. Vẫn yêu cầu đúng một lần lưu và không tự tạo thêm lượt AI.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +283 / −86. Xem SHA và kiểm tra CI tại PR.
