## Nghiệm thu Chiếc khóa kéo trên giao diện staging

Refs #352 · `docs/verify-fresh-screenplay-on-staging` → dev `2e1b999cd16f4b6e64a2974aca85560be5958a0c` · Dự kiến bổ sung dưới 180 dòng.

Giữ nháp. [Kết quả Phase 2.6](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/verify-fresh-screenplay-on-staging/docs/plans/family-film-workflow-reliability/phase-26-352.md) và [hai lượt trước khi sửa](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/verify-fresh-screenplay-on-staging/docs/plans/family-film-workflow-reliability/staging-352.md). Bản gốc dừng khi sửa dàn cảnh do 503. Hai lần chủ động tiếp tục giữ đúng lượt. Khớp 4/6 bản, 6 phản hồi và 3 lần từ chối. Dàn cảnh lưu đạt 3 mốc, trượt 1 do kéo nhầm cạnh nắp va-li, 5 chưa xác minh. Writer gặp 503. Đối chứng 301 giây dừng tại Story Plan với 503. Không có PDF, giữ #352 mở, AI đã tắt lại và Gemini không gắn billing.

- PR tài liệu. Không áp dụng kiểm thử đỏ và xanh. `python -m pytest -q tests/test_metric_v1.py tests/test_golden_run_evidence_staging.py` đạt 62/62.
- Kiểm các liên kết nội bộ, nguồn, mốc truy vết và băm phản hồi. Giữ ảnh và bản lưu chi tiết ngoài Git.
- Checkout riêng, không nạp dotenv, SQLite và dữ liệu thử tạm. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 121 dòng, thêm 116, xóa 5.
