Refs #355

## Phép so sánh ở bước 11

Nhánh `docs/benchmark-gemini-by-stage` → `dev`, nền `6b27c35021d42605dfe4fb358b53a668ffe63534`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/benchmark-gemini-by-stage/docs/plans/benchmark-gemini-by-stage/plan.md). Dự kiến 120–420 dòng.

- RED/GREEN không áp dụng cho PR đo và tài liệu, không sửa hành vi sản phẩm. Kiểm `shasum -a 256 -c SHA256SUMS`, kiểm đủ 4+2 bằng hướng dẫn manifest, đọc lại trace và chạy `python -m pytest -q tests/test_benchmark_diff.py` từ backend. Thử lệch từng điều kiện để chắc chắn không ghép nhầm cặp.
- Kiểm `pnpm typecheck && pnpm lint && pnpm test && pnpm build`, `git diff --check origin/dev...HEAD` và tổng dòng. Không đính kèm dữ liệu riêng hay khóa. Tách kết quả quan sát khỏi kết luận chọn model. Không thay cấu hình đang chạy hoặc bật billing.
