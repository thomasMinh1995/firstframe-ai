# Streaming UI 09 · Dừng Làm rõ, Story plan và góp ý khung truyện

Tính năng P0 · `feat/story-stream-stop` → `dev` từ `9610f9e90eac6fb0dca5943b339acf7c62280005` sau #724. Phụ thuộc #711. [Issue #726](https://github.com/thomasMinh1995/firstframe-ai/issues/726) · [Nghiệm thu](pr-9-body.md). Dự toán 440 dòng, tối đa 499.

Cho phép dừng analyze, clarify, plan và review khi chọn v2 bằng query. Giữ v1 mặc định và giữ bản đã lưu nếu chỉ đóng kết nối. Với v2, lưu khung dưới dạng đề xuất kèm mã generation trong cùng giao dịch. Chỉ nhận khung đầu khi lượt hoàn tất và người gọi không chọn `proposal_only`. Khi dừng, giữ bản đang viết và góp ý cũ, chỉ đổi critic còn chờ của đúng generation sang `failed` không kèm mã lỗi. Kiểm tra chặn trước khi gọi provider, trước critic, lúc lưu và khi có thay đổi ở tab khác.

Kiểm đỏ bằng cách giữ critic sau khi checkpoint commit, gửi POST hủy rồi nhả. Trên nền dự kiến thiếu đăng ký lượt hoặc tiếp tục lưu góp ý. Kiểm lại chính ca đó, các nhánh hủy trước lưu, sau lưu, hai tab, mất mạng, rollback và quyền truy cập. Kiểm bộ đọc với `streaming-checkpoint.cjs` qua `pnpm test` và chạy `node tests/streaming-acceptance.browser.cjs` không lọc ca.

## Kiểm tra

Dùng `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local`, SQLite, dataset và ảnh trong thư mục tạm, provider giả. Trong backend chạy `python -m pytest -q tests/test_story_cancel.py` trước và sau thay đổi. Sau đó chạy `python -m pytest -q tests/test_story_cancel.py tests/test_plan_content_checkpoint.py tests/test_plan_recovery.py tests/test_projects.py tests/test_plan_review_diagnostics.py tests/test_recover_plan_review.py tests/test_provider_checkpoint_recovery.py tests/test_lf01_story_plan_tracing.py tests/test_moment_plan.py tests/test_empty_qwen_advice.py tests/test_stream_operations.py tests/test_stream_control.py tests/test_stream_protocol.py tests/test_assistant_cancel.py tests/test_authentication.py tests/test_project_ownership.py tests/test_test_environment_isolation.py`.

Trong frontend cài từ lockfile, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `pnpm test:browser:screenplay-mobile` ở 320, 390 px với fixture Workspace. Tại gốc kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Mở nháp, đối chiếu diff và review toàn bộ CI theo SHA cuối.

Bổ sung trên bản ghép với `4631aa31d2` hai bộ tạo và kiểm chứng sự kiện cùng hai bộ kiểm ràng buộc góp ý. Chạy lại bằng lệnh pytest trên, thêm `tests/test_story_evidence_checks.py tests/test_generate_workflow.py tests/test_plan_review_constraints.py tests/test_story_plan_review_contract.py`. Đo bằng `node tests/stream-metrics.browser.cjs 1`. Giữ critic trên fixture SI-03, dùng bộ đọc từ `projectsApi.ts` với các lựa chọn có hoặc chưa có bản viết và có hoặc không bật `proposal_only`. Thử đọc v1, v2, dừng và đóng kết nối riêng. Đua POST hủy với lệnh nhả critic rồi so GET, generation, bản viết và số gọi.
