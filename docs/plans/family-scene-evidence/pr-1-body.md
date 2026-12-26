Refs #342

## Đối chiếu 58 mốc trên 12 bản lưu

Giữ bộ v1 và dữ liệu QA riêng. Xác định phần bắt buộc của brief, giới hạn sáng tạo và khác biệt với bản duyệt. Ghi nguồn sai lệch đầu tiên tại [báo cáo](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/audit-family-brief-requirements/docs/evaluations/family-source-audit-25-26.md).

[Plan 01](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/audit-family-brief-requirements/docs/plans/family-scene-evidence/plan.md) · `docs/audit-family-brief-requirements` → `dev` · nền `e4da84b84478ddc1ff902d4db16b6df0d5713f5e` · dự toán 150 dòng.

## Kiểm chứng

- RED/GREEN không áp dụng cho tài liệu và đối chiếu ngoại tuyến. Từ backend chạy `python -m pytest -q tests/test_metric_v1.py tests/test_metric_v1_1.py tests/test_golden_run_evidence.py`.
- So 12 phiếu, 580 mốc qua năm tầng, 130 dòng điểm dừng và toàn bộ dẫn chiếu nguồn. Giữ Refs khi chưa có số đo đọc diễn.

- Checkout cách ly, SQLite tạm, không nạp dotenv. Frontend dùng lockfile, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Head đã kiểm `___HEAD___` · tổng thêm và xóa ___DIFF___/499. ___TESTS___
- ___GATE___
