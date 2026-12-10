# LF-01 · Trace backend Story plan

- Task feature, nhánh `feat/lf-01-story-plan-tracing`, base `dev` tại `47dba68657541be4342389136509dfe8abeef2c3`.
- Phạm vi gồm API tạo Story plan trực tiếp và stream. Mặc định tắt. Chỉ xuất payload đầy đủ tới Langfuse loopback khi cấu hình đủ và kết nối đi trực tiếp.
- Trả `X-FirstFrame-Trace-Id` trên stream, ghép cùng trace backend cả khi planner lỗi. Trình tự NDJSON, quyền nhận đề xuất, trạng thái critic và việc lưu checkpoint vẫn theo hợp đồng hiện có.
- Ghi model, release, tên/biến thể/hash prompt, hash schema, input/output và các mốc. Payload lỗi cho biết plan đã lưu hay chưa và trạng thái critic đã lưu.
- Kiểm đỏ/xanh với SQLite, model và exporter giả. Gồm ca planner lỗi, lưu từ tab khác sau checkpoint, kết nối đi qua proxy và khởi tạo SDK ngoài event loop. Smoke SDK 5.3 trong bộ nhớ so khớp trace ID.
- Theo dõi tiêu chí nghiệm thu tại issue [#295](https://github.com/thomasMinh1995/firstframe-ai/issues/295) và CI tại draft PR [#296](https://github.com/thomasMinh1995/firstframe-ai/pull/296).
