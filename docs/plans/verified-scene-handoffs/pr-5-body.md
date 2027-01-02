## Nghiệm thu Chiếc khóa kéo trên giao diện staging

Refs #352 · `docs/verify-fresh-screenplay-on-staging` → dev `d10b022a3798ea9afe0828740aeb3982ea76cd2a` · Dự kiến dưới 200 dòng.

**Giữ nháp.** [Kết quả Phase 2.6](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/verify-fresh-screenplay-on-staging/docs/plans/family-film-workflow-reliability/phase-26-352.md) và [hai lượt trước khi sửa](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/verify-fresh-screenplay-on-staging/docs/plans/family-film-workflow-reliability/staging-352.md). Sáu lượt trên hai brief công khai, trong đó một đối chứng 301 giây. Đối chiếu 80 sự kiện, 10 phản hồi và 13 lần 503.

- `2e1b999` · Khớp 4/6 bản kiểm của Chiếc khóa kéo. Dàn cảnh lưu đạt 3 mốc, trượt 1 do kéo nhầm cạnh nắp va-li, 5 chưa xác minh. Writer gặp 503. Đối chứng 301 giây dừng tại Story Plan.
- `9485555` · Chặn cả hai ứng viên sai vật khi phát lại. Hai lượt mới gặp 503. Đo thời lượng riêng trên phản hồi Writer cũ, chưa đạt khoảng 120–180 giây.
- `d10b022` · [Chiếc khóa kéo](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B54b28b78074237c565087ef53e3d89a0) và [Chiếc cúc áo](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B9708844c5c595142487d5ad12c52c618) dừng ở Story Plan. Ba lần thử lại giữ nguyên đầu vào, prompt, schema và các bước đã đạt. AI đã tắt lại, Gemini không gắn billing. Chưa có PDF, chưa thể xác nhận 9/9 mốc và 2/2 điểm dừng.
- PR tài liệu, không áp dụng kiểm thử đỏ và xanh. `python -m pytest -q tests/test_metric_v1.py tests/test_golden_run_evidence_staging.py tests/test_provider_checkpoint_recovery.py tests/test_scene_performance_budget.py` đạt 207/207.
- Checkout riêng, tắt dotenv, cơ sở dữ liệu thử tạm. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với 39 bộ kiểm. Kiểm liên kết, nội dung và băm từng phản hồi. Lưu ảnh và nhật ký chi tiết ngoài Git.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Tổng 194 dòng, thêm 182, xóa 12.
