Closes #349

[Đọc báo cáo và ba trace](https://github.com/thomasMinh1995/firstframe-ai/blob/evaluation/compare-gemini-outline-review/docs/testing/gemini-outline-review-v1.md). Nhánh `evaluation/compare-gemini-outline-review` từ dev `69ff9df735a77fd8ac15422c8d9a95ebc0b9aad6`. Tổng 125 dòng thêm và xóa.

## Kết quả trước #350

- Gửi đúng ba request A/B đã lưu qua provider staging `gemini-3.5-flash-lite`. Giữ input, prompt, schema, bộ kiểm và 180 giây. Không tạo lại dàn cảnh, không góp ý, không gửi lại, không gửi đối chứng hay đáp án. Billing tắt. Provider web vẫn tắt.
- JSON 3/3, schema 3/3, phát hiện đúng 0/3, bỏ sót 3/3, dẫn chứng được chấp nhận 0/3. Trường báo lỗi đã trống ở phản hồi model. Không dùng kết quả âm tính làm căn cứ duy nhất để chuyển sang Writer.
- Đã xác minh 3/3 trace theo môi trường, release, model và quan hệ cha con. Khớp 15/15 hash và 9/9 số token. 15 kết quả cũ được đọc lại, không gọi thêm model. So điểm theo cùng đề, đánh dấu các cấu hình khác biệt trong báo cáo #344.
- [A-thu-lai](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B22d3ee02ba5c44cdbf8efad628572e0e&peek=c87d860452c10100&observation=c87d860452c10100&traceId=22d3ee02ba5c44cdbf8efad628572e0e&timestamp=2026-12-12T16%3A09%3A39.619Z) · [B-luot-1](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B10c73e64b6504713add86635902338de&peek=99d013303e71dd9b&observation=99d013303e71dd9b&traceId=10c73e64b6504713add86635902338de&timestamp=2026-12-12T16%3A10%3A20.721Z) · [B-luot-2](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B06917e9b54db48b28b1660e98ba2bdca&peek=10b0688986594ee8&observation=10b0688986594ee8&traceId=06917e9b54db48b28b1660e98ba2bdca&timestamp=2026-12-12T16%3A10%3A52.029Z)

## Kiểm chứng

RED/GREEN N/A vì PR chỉ ghi kết quả QA. Đã chạy `python -m scripts.outline_replay` trên 6 bộ kết quả và `python -m scripts.benchmark_diff` từ [#380](https://github.com/thomasMinh1995/firstframe-ai/pull/380). Chấm lại 18/18, khớp dữ liệu và bảng. Không đưa nội dung kiểm cuối hay phản hồi thô vào Git.

Kiểm tra checkout sạch, SQLite tạm, dotenv tắt. `python -m pytest -q` đạt 1251, một kiểm thử lịch sử bỏ qua. Nhóm liên quan đạt 65/65. `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt với 37 bộ frontend. Mobile 48/48. Đã mở từng trace và kiểm liên kết.
