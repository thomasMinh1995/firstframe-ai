# Streaming UI 10 · Dừng đề xuất dàn cảnh và phác hình

Tính năng P0 · `feat/outline-sketch-stop` → `dev` từ `9610f9e90eac6fb0dca5943b339acf7c62280005` sau #724. Phụ thuộc #711. [Issue #727](https://github.com/thomasMinh1995/firstframe-ai/issues/727) · [Nghiệm thu](pr-10-body.md). Dự toán 425 dòng, tối đa 499.

Bổ sung điều khiển v2 cho scene-suggestions, scene-sketches và screenplay-sketches. Kiểm trước sinh, trước công bố tệp và lúc gắn kết quả vào đúng lượt. Dừng chỉ giải phóng mục pending tương ứng, không đổi dàn cảnh, kịch bản hoặc ảnh đã chọn. Tách tệp đang ghi và ảnh công bố. Thử lỗi dọn tệp, hai dự án, hai tab, ngắt kết nối, nút Bỏ, v1 và tắt khả năng dừng.

Kiểm đỏ khi giữ ảnh ngay trước công bố rồi gửi hủy. Trên nền dự kiến chưa có lượt điều khiển nên ảnh vẫn được lưu. Kiểm lại ca này cùng các trường hợp trước gọi, lưu thắng, provider lỗi và lặp mã yêu cầu. Kiểm quyền và cách ly tệp với ảnh PNG giả trên đĩa tạm.

## Kiểm tra

Dùng `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local`, SQLite, dataset và ảnh trong thư mục tạm, provider giả. Trong backend chạy `python -m pytest -q tests/test_sketch_cancel.py` trước và sau thay đổi. Sau đó chạy `python -m pytest -q tests/test_sketch_cancel.py tests/test_scene_sketches.py tests/test_scene_suggestions.py tests/test_screenplay_image_source.py tests/test_scene_sketch_continuity.py tests/test_scene_sketch_prompt.py tests/test_stream_operations.py tests/test_stream_control.py tests/test_stream_protocol.py tests/test_assistant_cancel.py tests/test_authentication.py tests/test_project_ownership.py tests/test_test_environment_isolation.py`.

Trong frontend cài từ lockfile, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `pnpm test:browser:screenplay-mobile` ở 320, 390 px với fixture Workspace. Tại gốc kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Mở nháp, đối chiếu diff và review toàn bộ CI theo SHA cuối.

Bổ sung vào lệnh pytest trên `tests/test_scene_staging.py tests/test_screenplay_pdf.py tests/test_scene_development.py tests/test_scene_outline.py tests/test_staging_recovery.py tests/test_staging_gemini.py tests/test_staging_scene_evidence.py tests/test_screenplay_writing.py tests/test_screenplay_review.py tests/test_staging_writer_handoff.py tests/test_bilingual_scene_development.py tests/test_scene_development_order.py`. Trên bản ghép với `4631aa31d2` kiểm thêm `tests/test_story_evidence_checks.py tests/test_generate_workflow.py tests/test_plan_review_constraints.py tests/test_story_plan_review_contract.py`. Dùng `node tests/streaming-acceptance.browser.cjs` không lọc ca và `node tests/stream-metrics.browser.cjs 1` với fixture SI-03.

Đối chiếu bộ đọc từ `projectsApi.ts` với FastAPI trên loopback, SQLite tạm và provider giả. Thử list, append, develop, staging và hai loại phác hình. Giữ provider hoặc bước lưu rồi thử v1, v2, về v1, tắt hủy, dừng ở từng bước và đóng kết nối. Đua lệnh nhả với POST hủy sáu lần mỗi luồng. So sánh GET, dự án, số gọi, thư mục tạm và PNG tham chiếu. Tạo lỗi dọn tệp liên tiếp, kiểm cảnh báo và gọi lại `cleanup_pending(project_id, request_id, asset_id)` đúng lượt sau khi khắc phục lỗi đĩa. Lệnh này chỉ xóa tên tệp tạm, không tự đổi trạng thái lượt.
