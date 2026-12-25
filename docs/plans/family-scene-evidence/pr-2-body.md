Refs #310

## 02 · Chuẩn hóa golden dataset gia đình v1.1 và bảo toàn bộ v1

Tách phiên bản bộ QA, brief và phiếu. Manifest v1.1 dẫn về tệp gốc, chỉ cho phép bốn trường brief vào đầu vào sinh. Theo quyết định ngày 25/12/2026, Huy giữ vạt áo là tùy sáng tác ở phiếu v1.1 từ brief, vẫn bắt buộc khi tiếp tục cảnh đã duyệt có chi tiết này. Giữ nguyên v1.

[Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/___HEAD___/docs/plans/family-scene-evidence/plan.md) · `docs/version-family-golden-briefs` → `dev` · nền `e397b65540b7dd7b96cb317f31b633b141b3a5f8`

## Kiểm chứng

- RED/GREEN không áp dụng cho tài liệu và manifest. Chạy `shasum -a 256 -c SHA256SUMS` và đoạn kiểm trong README của bộ v1.1.
- Từ backend chạy `python -m pytest -q tests/test_metric_v1.py tests/test_metric_v1_1.py tests/test_golden_run_evidence.py` trong checkout cách ly, SQLite tạm, tắt dotenv. ___LOCAL___
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. ___UI___
- Đối chiếu số ca, dấu băm và thứ tự các trường. Chạy riêng hai phiếu trên cùng đầu ra. ___QA___
- Head `___HEAD___` · tổng thêm và xóa ___DIFF___/499 dòng. Giữ issue mở đến khi đủ bằng chứng.
