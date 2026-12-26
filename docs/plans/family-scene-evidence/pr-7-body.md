Refs #802

## Kiểm cảnh đủ điều kiện giữ lại và hai điểm nối khi ghép

Chốt cảnh, thứ tự, thời lượng và chuyển cảnh theo bản nguồn. Tách cảnh thô khỏi bản ghép và kiểm lần nữa trước Writer. Giữ ID khi tiếp tục nháp. Đối chiếu hai vai trao vật, thời điểm và trạng thái vật từ chính cảnh hoặc khối đã có.

[Plan 07](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/preserve-only-verified-scenes/docs/plans/family-scene-evidence/plan.md) · `fix/preserve-only-verified-scenes` → `dev` · nền `1071098d11f6f856b278db05e446ad9946ac9498` · dự toán 499 dòng.

## Kiểm chứng

- Trong `backend` chạy `python -m pytest -q tests/test_scene_assembly.py`. RED khi giữ nhầm cảnh, đổi ID lúc tiếp tục hoặc bỏ lọt điểm nối. GREEN khi kiểm đúng ở đầu, giữa, cuối và cả khi sửa một cảnh.
- Chạy `test_outline_replay.py`, `test_retry_scene_cut.py`, `test_outline_direction_handoff.py` và toàn bộ backend. Phát lại cảnh đầu Chậu húng ở lượt 26, đối chiếu dấu băm, thử khôi phục cảnh từng bị giữ nhầm.

- Checkout cách ly, SQLite tạm, không nạp dotenv. Frontend dùng lockfile, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Head đã kiểm `___HEAD___` · tổng thêm và xóa ___DIFF___/499. ___TESTS___
- ___GATE___
