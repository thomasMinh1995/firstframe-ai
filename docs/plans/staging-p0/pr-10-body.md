Closes #346

Kiểm cấu hình Gemini ngay sau #337. Thêm công cụ kiểm schema OutlineCutReview với giới hạn một yêu cầu, tách khỏi provider #347.

- Nhánh `qa/check-gemini-quota-and-schema` → `dev`. Base `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825`. Đã đồng bộ dev `9a1e0abaef00a9bef2ec5152615eac8e5d08409f`. Tổng 208 dòng.
- Checkout sạch, tắt dotenv, SQLite tạm, dữ liệu hư cấu. Không đưa khóa hoặc dữ liệu tài khoản vào Git.
- Backend chạy `python -m pytest -q tests/test_gemini_probe.py`. Năm test đỏ vì chưa có `scripts.gemini_probe`. Sau sửa 5/5 đạt với phản hồi giả, gồm HTTP 429, sai schema và thiếu nội dung. Kiểm bổ sung trên `6f2ecba` trượt vì lỗi 402 thiếu chỉ dẫn dừng và kiểm billing. Sau sửa 6/6 đạt. Ruff đạt trên các tệp Python mới.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` thành công.
- Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
- [Hướng dẫn và bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/qa/check-gemini-quota-and-schema/docs/testing/gemini-probe.md).

## Nghiệm thu project không gắn billing

Ngày 12/12/2026, `firstframe-gemini-staging` có Gemini API, `billingEnabled=False` và Free level với 15 RPM, 250.000 TPM, 500 RPD cho `gemini-3.5-flash-lite`. Đã gửi đúng một yêu cầu hư cấu qua `probe` trên `64dd7d3a2965709aa04f4ee2f053d6303870884f`. HTTP 200, model trả về đúng ID, 1.298 ms, 52 token đầu vào và 59 đầu ra, tổng 111. Qua `OutlineCutReview`, trả cảnh 1, bắt đúng hành động “Mẹ mở cửa.” sau mốc đặt bút và qua `grounded_problem`. Chưa đo A/B, không gọi lại và giữ provider VM ở `disabled`.

Khóa nằm trong GitHub Environment staging. Không thay đổi billing VM. Hạn mức thử 1/1 đã dùng hết. Khi #372 được squash vào dev, #347 chỉ kiểm tích hợp qua phản hồi mô phỏng.
