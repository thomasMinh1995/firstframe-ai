Refs #354

Nhánh `feat/route-models-by-workflow-stage` → `dev` từ `1858c59506c684ba9b977af7ef0137e39addb7b4`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/route-models-by-workflow-stage/docs/plans/route-models-by-workflow-stage/plan.md). Dự toán 370–490 dòng.

- Backend cách ly SQLite tạm, dotenv tắt. Chạy `python -m pytest -q tests/test_stage_models.py` trong backend. Đỏ khi cấu hình từng bước bị bỏ qua, kiểm đi theo model sinh, trace thiếu và nháp vẫn tiếp tục sau đổi bộ kiểm. Xanh khi định tuyến, checkpoint, ngân sách và trace đúng. Bằng chứng ___
- Chạy hồi quy backend, `python -m pytest -q deploy/staging/tests`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build` trong frontend, mobile 320 và 390 px, kiểm diff. Kết quả ___
- Chỉ kiểm giả lập. Không bật billing hoặc đổi dịch vụ. Chờ #409 và kiểm Langfuse thật theo #353, #355. SHA, số dòng và cách quay lại ___
