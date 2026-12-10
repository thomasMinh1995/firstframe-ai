# SEC-08 · Chuyển xử lý gói dataset sang worker

- Issue [#275](https://github.com/thomasMinh1995/firstframe-ai/issues/275).
- Nhánh `fix/dataset-transfer-worker`, base `dev`, SHA `e817483710578b37b09e10089f6f6031de616667`.
- Dự toán 90–170 dòng thêm và xóa. Độc lập với PR giới hạn body.

## Nghiệm thu

- Đọc theo luồng trong API, với ngưỡng hiện hành của gói. Chuyển parse JSON, kiểm schema/checksum và thao tác SQLite sang worker thread.
- Preview, compare và import vẫn giữ mã lỗi, ràng buộc xung đột và giao dịch rollback. Trong lúc xử lý gói, API vẫn trả health check.

## Kiểm chứng

- Dùng `tests/test_dataset_bundle.py::test_bundle_worker_keeps_health_responsive` với bundle tạo từ dữ liệu thử và health check chung một event loop. Kỳ vọng RED trên baseline vì worker được mô phỏng đang chặn event loop.
- Lặp ca trên bản sửa. Chạy bộ test dataset, toàn bộ backend trên SQLite tạm, dotenv tắt, và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend.
- Tự review diff trên GitHub và chờ bốn check của head.

Trên baseline, health check hết thời gian chờ ở cả bốn ca. Sau sửa, cả bốn ca và 67 kiểm thử dataset/demo đều xanh. Backend có 966 ca đạt và 1 skipped. Chuỗi kiểm tra frontend đạt với 31 suite.
