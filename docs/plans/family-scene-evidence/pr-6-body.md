Refs #801

## Kiểm người thực hiện và dẫn chứng ngay trên bản dàn cảnh hiện tại

Sau #725, đối chiếu từng hành động với lời tác giả ở dàn cảnh và Writer. Phân biệt lời nói với việc đã làm. Giữ lỗi đã chứng minh, tạm dừng khi chưa phân vai được. Ràng buộc lần kiểm có sẵn với đúng cảnh, yêu cầu và câu được trích.

[Plan 06](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/ground-outline-review-in-scene-evidence/docs/plans/family-scene-evidence/plan.md) · `fix/ground-outline-review-in-scene-evidence` → `dev` · nền `1f8e9eb4e77765ea9627d8f3f9ff4aca301585a1` · dự toán 495 dòng.

## Kiểm chứng

- Trong `backend` chạy `python -m pytest -q tests/test_scene_review_anchors.py`. RED khi sai người lọt, trích nhầm bị dùng để sửa hoặc thiếu bằng chứng vẫn sinh lại. GREEN khi chặn đúng ở cả hai tầng, bảo toàn phần đã xác minh và không phát sinh lượt model.
- Chạy suite backend, gồm `test_sequence_verdict.py` và `test_review_evidence_selection.py`. So sánh ngoại tuyến trước khi đo lại sáu ca trên staging sau squash.

- Checkout cách ly, SQLite tạm, không nạp dotenv. Frontend dùng lockfile, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Head đã kiểm `___HEAD___` · tổng thêm và xóa ___DIFF___/499. ___TESTS___
- ___GATE___
