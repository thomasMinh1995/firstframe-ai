Refs #601

## Gọi Vertex bằng ADC

`feat/gemini-vertex-transport` → `dev` · `docs/plans/vertex-ai/plan.md`

Tách hàm gửi HTTP trong `gemini_provider.py`. Thêm đường gọi Vertex nội bộ, chưa chọn qua factory. Khai báo trực tiếp `google-auth` và dependency HTTP cần thiết trong `backend/requirements.txt`. Dùng chung xử lý JSON, lỗi và ngân sách của Gemini.

## Kiểm chứng

- Nền `4db8fed`, mã kiểm `f5b1ccc`. Worktree riêng, SQLite tạm, `PYTHON_DOTENV_DISABLED=1`, fixture tổng hợp. Tổng 472 dòng thêm và xóa.
- Chạy từ `backend/` với mock, không gọi model thật.
```sh
python -m pytest -q tests/test_vertex_transport.py tests/test_gemini_provider.py
```
- Trước sửa có 22 ca thất bại vì thiếu `VertexTransport`, 34 ca cũ đạt.
- Sau sửa 56 ca đạt. Bổ sung test danh tính GCE qua metadata giả, chạy lại đạt 57/57. ADC và endpoint mô phỏng, kiểm refresh, timeout, chặn redirect và lỗi 401/403/429/503.
- Kiểm ngoại tuyến với google-auth thật, mô phỏng OAuth cá nhân và metadata VM. Mỗi trường hợp tái sử dụng một token cho hai yêu cầu, chặn kết nối ra ngoài.
- Ruff đạt. `python -m pytest -q` cho kết quả 4.204 ca đạt, 1 bỏ qua và 7 cảnh báo. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với 44 bộ test.
- Không đổi billing, IAM, secret hoặc lựa chọn backend trên staging. Chưa kích hoạt Vertex trong factory.
