# Staging FirstFrame trên Compute Engine

- Feature [#335](https://github.com/thomasMinh1995/firstframe-ai/issues/335)
- PR 1 `feat/deploy-staging-compose` vào `dev`
- Baseline `d173a287911b6b883dd69248f2725ba99a431c65`
- Dự toán dưới 499 dòng tổng thêm và xóa

## Thứ tự và nghiệm thu

1. Chạy `bash deploy/staging/smoke.sh` trong worktree cách ly. RED khi bản dev thiếu Compose. GREEN khi hai image chạy qua Caddy trên HTTPS, web và health trả 200, API riêng tư trả 401, dự án SQLite còn sau khi tạo lại backend.
2. Đóng gói đúng Next.js, FastAPI, prompt và font PDF. Chạy một backend worker với Firebase Google Auth. Gắn thư mục dữ liệu trên Persistent Disk và kiểm mount trước khi thay container.
3. Tạo workflow staging từ `dev`. Build theo SHA sau khi checks xanh, dùng GitHub Environment staging và Workload Identity Federation để chuyển bản build đến VM qua IAP. Giữ bản phát hành trước để rollback.
4. Review diff, chạy suite frontend theo skill và đợi các job CI. Sau squash vào `dev`, triển khai một SHA đã kiểm lên VM có đĩa staging, DNS HTTPS và Firebase test. Dùng hai tài khoản Google thử, ghi bằng chứng cho #152 rồi cập nhật PR đó. Gemini và vLLM thuộc đợt sau.

## Bằng chứng

- RED tại baseline. `docker compose config` báo thiếu `compose.staging.yaml`.
- GREEN tại checkout cách ly. Compose trả web và health 200, API riêng tư 401 qua HTTPS. Đọc lại hàng SQLite sau khi tạo lại backend. Chuỗi frontend qua 37 bộ test, typecheck, lint và build.
