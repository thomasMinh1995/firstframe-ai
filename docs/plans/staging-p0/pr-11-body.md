Closes #347

Thêm Gemini vào hợp đồng StructuredProvider. Nhánh `feat/add-gemini-structured-provider` → `dev`, base `5233e19fc6a28f9234ef4f664292e63c2c6bef58` sau #372. Tổng 413 dòng.

- Chỉ chọn bằng `AI_PROVIDER=gemini`. Chuyển system, input và JSON Schema qua HTTPS, giới hạn timeout theo bước và xác thực bằng model Pydantic gốc. Giữ metadata model, ID phản hồi và số token cho trace. Không chuyển hướng, gửi lại tự động hay thay provider sau lỗi.
- Checkout sạch, tắt dotenv và dùng SQLite tạm. `python -m pytest -q tests/test_gemini_provider.py` trượt 26/27 trên dev vì chưa hỗ trợ Gemini. Sau sửa 27/27 đạt. Rà thêm cờ chặn riêng cho prompt và ứng viên, trước sửa lọt cả hai. Sau sửa 34/34 đạt.
- 182/182 qua khi chạy thêm các suite OpenAI, Ollama, factory, profile, probe, trace, Story Plan và lượt tạo nháp. Backend đầy đủ 1.123 đạt, bỏ qua 1 kiểm thử lịch sử. Ruff đạt. Frontend qua `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Đối chiếu nhánh #339 bằng HTTP và SDK giả trong checkout ghép tạm. Kiểm riêng trường hợp đánh giá trả 429 sau khi lưu bản nháp. Checkpoint vẫn còn, không gửi lại. Bản ghép đầu mất số phiên bản trên trace. Sửa bộ lọc trong #373 và kiểm lại với cùng dữ liệu.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Không dùng secret thật, không phát sinh thêm yêu cầu Gemini. Kết quả thật của #346 chỉ xác minh schema mẫu. Chưa chuyển cấu hình VM, phần này thuộc #348.
