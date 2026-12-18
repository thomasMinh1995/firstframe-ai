Refs #601

## Chọn dịch vụ khi tạo GeminiProvider

`feat/gemini-backend-selection` → `dev` · [Kế hoạch](plan.md) · dự toán 360 dòng thêm và xóa.

Đọc cấu hình trong `GeminiProvider.from_env()`. Giữ factory và tên provider. Đưa dấu nhận diện Vertex vào metadata và trạng thái staging. Kiểm cả `workflow.py`, `draft_workflow.py` và trace khi tiếp tục bản nháp.

## Kiểm chứng cần ghi trước khi mở PR

- SHA nền, SHA đã kiểm, môi trường cách ly và số dòng thực tế ___
- Chạy từ `backend/` với mock, không gọi model thật.
```sh
python -m pytest -q tests/test_gemini_backend.py tests/test_provider_factory.py tests/test_runtime_profiles.py tests/test_staging_gemini.py tests/test_provider_checkpoint_recovery.py tests/test_gemini_scene_review.py
```
- Đỏ dự kiến. Khi chỉ có cấu hình Vertex, bản cũ đòi API key. Khi có cả khóa, bản cũ bỏ qua lựa chọn backend.
- Bằng chứng đỏ ___
- Điều kiện xanh. Kiểm hai hướng đổi backend cùng model, bản nháp cũ, cấu hình sai, disabled, auto và provider khác. Kiểm giới hạn theo lượt, schema screenplay, review, dữ liệu trace đã lọc. Trạng thái không gọi ADC hay model, chỉ phản ánh cấu hình.
- Bằng chứng xanh và kết quả kiểm tra chung trong kế hoạch ___
- Xác nhận không đổi billing, IAM, secret thật hoặc cấu hình chạy thực tế ___
