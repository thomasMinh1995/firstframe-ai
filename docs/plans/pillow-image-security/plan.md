# SEC-03 · Vá bộ đọc ảnh Pillow

- Issue [#249](https://github.com/thomasMinh1995/firstframe-ai/issues/249).
- Nhánh `fix/pillow-image-security`, PR vào `dev`, baseline `5406e9b51e366835b8d7231e995611219b94f606`.
- Dự toán 60–100 dòng thêm và xóa. Độc lập với các PR frontend đang mở.

## Phạm vi và nghiệm thu

- Nâng Pillow ở backend và môi trường MFLUX lên từ 13.0.0. MFLUX 0.23.0 khai báo Pillow từ 12.3.0.
- Giới hạn cả hai lần mở ảnh trong `validate_png` ở bộ đọc PNG. Giữ kiểm tra kích thước, một khung và tái mã hóa ảnh để bỏ metadata.
- Chạy test ảnh cảnh, xác thực tải ảnh và PDF với SQLite tạm. Dùng checkout sạch và `PYTHON_DOTENV_DISABLED=1`.
- Kiểm tra Pillow mới với bộ chạy MFLUX cách ly và tạo thử một ảnh tổng hợp nếu có bản model đã tải cục bộ.

## Kiểm chứng

- RED đã xác nhận trên baseline với `python -m pytest -q tests/test_scene_sketches.py -k png_decoder_only` từ backend. Test dùng PNG hợp lệ để kiểm tra hai lần mở ảnh chỉ dùng bộ đọc PNG.
- GREEN với cùng test. 51 ca ảnh, PDF và xác thực đã qua trên FastAPI 0.165.2 và Pillow 13.0.0, dùng SQLite tạm.
- Chuỗi frontend và 31 bộ test đã qua. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Tự review và theo dõi toàn bộ CI trên head PR.
- Bộ chạy MFLUX dùng Pillow 13.0.0. Smoke GPU dùng ảnh thử, nhưng vượt timeout 180 giây khi chạy ngoài sandbox. Fixture tạo ảnh và PDF kèm ảnh đã qua.
