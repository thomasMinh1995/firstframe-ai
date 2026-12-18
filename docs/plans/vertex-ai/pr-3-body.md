Closes #601

## Đóng gói staging và hướng dẫn chuyển đổi

`feat/staging-gemini-backend` → `dev` · [Kế hoạch](plan.md) · dự toán 420 dòng thêm và xóa.

Cập nhật `.github/workflows/staging.yml`, `compose.staging.yaml`, `deploy/staging/{runtime.sh,install.sh,smoke.sh,README.md}` và ví dụ biến môi trường. Thay điều kiện dựa vào sự có mặt của khóa trong cài đặt và kiểm tra release bằng lựa chọn backend tường minh.

## Kiểm chứng cần ghi trước khi mở PR

- SHA nền, SHA đã kiểm, môi trường cách ly và số dòng thực tế ___
- Chạy từ gốc repo với mock, không gọi model thật.
```sh
python3 -m unittest discover -s deploy/staging/tests && bash deploy/staging/smoke.sh
```
- Đỏ dự kiến. Thêm test vào `test_deploy.py` và `test_actions.py`. Script cũ từ chối Vertex không có khóa hoặc bỏ qua chế độ đã chọn.
- Bằng chứng đỏ ___
- Điều kiện xanh. Dùng giá trị giả thử Developer → Vertex → Developer → disabled. Chỉ Developer nhận secret, chỉ Vertex nhận dự án và vị trí. Kiểm cấu hình backend, trạng thái, quyền tệp 600 và rollback. Frontend, proxy, log và archive không nhận bí mật. Không kết nối GCP.
- Bằng chứng xanh và kết quả kiểm tra chung trong kế hoạch ___
- Xác nhận không đổi billing, IAM, secret thật hoặc cấu hình chạy thực tế ___
