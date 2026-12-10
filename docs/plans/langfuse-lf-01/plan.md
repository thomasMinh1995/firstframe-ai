# LF-01 · Trace backend Story plan

- Task feature, nhánh `feat/lf-01-story-plan-tracing`, base `dev` tại `47dba68657541be4342389136509dfe8abeef2c3`.
- Phạm vi gồm API tạo Story plan trực tiếp và stream. Mặc định tắt, chỉ xuất payload đầy đủ tới Langfuse loopback khi cấu hình đủ.
- Trả `X-FirstFrame-Trace-Id` trên stream, ghép cùng trace backend cả khi planner lỗi. Trình tự NDJSON, quyền nhận đề xuất, trạng thái critic và việc lưu checkpoint vẫn theo hợp đồng hiện có.
- Ghi model, release của build, tên/biến thể/hash prompt, hash schema, input/output và các mốc. Kiểm ca lỗi exporter để đảm bảo app vẫn lưu plan.
- Kiểm đỏ/xanh trên checkout sạch với SQLite, fake model và fake Langfuse. RED có hai lỗi do thiếu trace ID và trace khi planner lỗi. GREEN đạt 1.000 test backend, 1 skip có sẵn. Smoke SDK 5.3 dùng exporter trong bộ nhớ, header khớp trace ID. Frontend đạt typecheck, lint, 34 suite và build.
- Theo dõi triển khai và tiêu chí nghiệm thu tại issue [#295](https://github.com/thomasMinh1995/firstframe-ai/issues/295).
