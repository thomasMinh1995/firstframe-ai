Closes #346

Kiểm cấu hình Gemini ngay sau #337. Thêm công cụ kiểm schema OutlineCutReview với giới hạn một yêu cầu, tách khỏi provider #347.

- Nhánh `qa/check-gemini-quota-and-schema` → `dev`. Base `0a4d84a1de8ce01ff0ce681ab5b8ffa0b0241825`. Tổng 191 dòng.
- Checkout sạch, tắt dotenv, SQLite tạm, dữ liệu hư cấu. Không đưa khóa hoặc dữ liệu tài khoản vào Git.
- Backend chạy `python -m pytest -q tests/test_gemini_probe.py`. Năm test đỏ vì chưa có `scripts.gemini_probe`. Sau sửa 5/5 đạt với phản hồi giả, gồm HTTP 429, sai schema và thiếu nội dung. Kiểm bổ sung trên `6f2ecba` trượt vì lỗi 402 thiếu chỉ dẫn dừng và kiểm billing. Sau sửa 6/6 đạt. Ruff đạt trên các tệp Python mới.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` thành công.
- Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
- [Hướng dẫn và bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/qa/check-gemini-quota-and-schema/docs/testing/gemini-probe.md).

## Còn chờ nghiệm thu

Model dự kiến `gemini-3.5-flash-lite` có hạn mức hiển thị 15 RPM, 250.000 TPM và 500 RPD. AI Studio báo `Prepayment required` cho `firstframe-staging` dù trang hạn mức hiển thị Free level. Chưa bật Gemini API, chưa tạo khóa và chưa gửi yêu cầu thật. Không đổi billing của VM. Chờ xác minh project không gắn billing trước khi thử schema và mở #347.
