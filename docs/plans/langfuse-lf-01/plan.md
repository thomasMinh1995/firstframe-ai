# LF-01 · Trace backend Story plan

- Task feature, nhánh `feat/lf-01-story-plan-tracing`, base `dev` tại `47dba68657541be4342389136509dfe8abeef2c3`.
- Phạm vi gồm API tạo Story plan trực tiếp và stream. Mặc định tắt. Chỉ xuất payload đầy đủ tới Langfuse loopback khi cấu hình đủ và kết nối đi trực tiếp.
- Trả `X-FirstFrame-Trace-Id` trên stream, ghép cùng trace backend cả khi planner lỗi. Trình tự NDJSON, quyền nhận đề xuất, trạng thái critic và việc lưu checkpoint vẫn theo hợp đồng hiện có.
- Ghi model, release của build, tên/biến thể/hash prompt, hash schema, input/output và các mốc. Kiểm ca lỗi exporter để đảm bảo app vẫn lưu plan.
- Kiểm đỏ/xanh với SQLite, fake model và fake Langfuse. Có test hồi quy cho trace khi planner lỗi và cho kết nối đi qua proxy. GREEN đạt 1.001 test backend và 1 skip có sẵn. SDK 5.3 dùng exporter trong bộ nhớ để so khớp trace ID. Frontend đạt typecheck, lint, 34 suite và build.
- Theo dõi tiêu chí nghiệm thu tại issue [#295](https://github.com/thomasMinh1995/firstframe-ai/issues/295) và CI tại draft PR [#296](https://github.com/thomasMinh1995/firstframe-ai/pull/296).
