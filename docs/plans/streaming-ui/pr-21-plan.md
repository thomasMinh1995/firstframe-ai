# Streaming UI 21 · Báo phiên bản nháp mới sau khi lưu
P1 · `feat/draft-run-event-feed` → `dev` tại `05cddb1eae04b76c4f3816ba7f637c61dd4a6bb7` · Sau PR 2 và 3 · [Issue #793](https://github.com/thomasMinh1995/firstframe-ai/issues/793). Dự kiến 440 dòng, tối đa 499.

Closes #793

## Hành vi
Bật `FIRSTFRAME_DRAFT_RUN_EVENTS=true` cho GET `/api/projects/{project_id}/draft-runs/{run_id}/events`. Mặc định tắt. Tắt cờ cho các kết nối mới để quay lui. Giữ các GET trạng thái và candidate. Bản cũ tiếp tục polling. Dùng dữ liệu thử của luồng tạo nháp, giữ nguyên bản đang viết.

NDJSON mở bằng meta v2, ràng buộc dự án và lượt. Mỗi `draft_state` chỉ báo trạng thái và hai phiên bản đã commit. Đọc lại khi đăng ký, chia sẻ lần đối chiếu khi worker khác tiến trình. Không lặp nghiệp vụ AI. Bản cuối phân biệt ready, partial, failed, interrupted, cancelled và needs_input. Chỉ mở lại khi tác giả tiếp tục.

## Kiểm tra
Trên SHA nền chạy `python -m pytest -q tests/test_draft_events.py` từ backend. Giữ worker sau cảnh đầu, tab thứ hai chưa có GET events. Chạy lại cùng ca sau sửa, kiểm Story plan, dàn cảnh, cảnh đầu, hai tab, mất tín hiệu, thu hồi quyền, chậm và ngắt kết nối. Kiểm thêm `test_draft_runs.py`, `test_draft_progress.py`, `test_project_ownership.py`, `test_authentication.py` và `test_pending_scene_draft.py`. SQLite, dataset, ảnh và provider giả cách ly, tắt dotenv.

Từ frontend chạy `npm ci`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, `pnpm test:browser:screenplay-mobile` và `node tests/streaming-acceptance.browser.cjs` đủ 16 ca. So trễ hiển thị với polling ở PR 22. Kiểm `git diff --check origin/dev...HEAD`, `git diff --numstat origin/dev...HEAD`, issue, CI và tự review trước khi squash.
