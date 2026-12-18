Refs #601

## Chọn dịch vụ khi tạo GeminiProvider

`feat/gemini-backend-selection` → `dev` · `docs/plans/vertex-ai/plan.md`

- `GEMINI_BACKEND` mặc định là `developer`. Chỉ `vertex` dùng ADC, dự án riêng và vị trí global. Cấu hình sai dừng trước khi gọi. Công cụ thử quota chỉ dành cho Developer cũng dừng khi chọn backend khác.
- Giữ tên provider `gemini` và cấu hình cũ của Developer. Chỉ Vertex thêm dấu nhận diện trong metadata. So sánh cấu hình hiện có chặn trộn dịch vụ giữa lượt. Trạng thái staging đã xác thực báo backend. Trace chỉ thêm nhãn `vertex` khi chọn Vertex, không chuyển ID dự án hay thông tin xác thực.
- Không đổi billing, IAM, API, secret hoặc backend đang chạy. Cấu hình đóng gói staging thuộc PR 3.

## Kiểm chứng

Từ `25351c2`, mã `dc3333e`, cập nhật theo `dev` ở `2edbce8` sau #606 và kiểm lại `72bf76f`. Tổng 287 dòng thêm và xóa. Worktree riêng, SQLite tạm, tắt dotenv, dùng ADC và HTTP giả. Chạy từ `backend/`.

```sh
python -m pytest -q tests/test_gemini_backend.py tests/test_provider_factory.py tests/test_runtime_profiles.py tests/test_staging_gemini.py tests/test_provider_checkpoint_recovery.py tests/test_gemini_scene_review.py
python -m pytest -q tests/test_gemini_probe.py
```

- Trên nền cũ, 21 ca thất bại và 138 ca đạt. Khi thiếu khóa, Vertex bị yêu cầu nhập API key. Khi có khóa, lựa chọn backend bị bỏ qua. Sau sửa 159/159 đạt, gồm giới hạn và phát lại, timeout, schema, trace và đổi backend hai chiều với cùng model.
- Công cụ kiểm quota từ 3 lỗi gửi nhầm sang HTTP giả và 6 ca đạt lên 9/9. Cô lập thêm 3 ca hợp đồng từng chịu ảnh hưởng của shell. Kiểm tích hợp bổ sung đạt 172/172.
- Sau #606, chạy chung hai nhóm trên nền mới được 24 lỗi và 144 ca đạt. Cùng bộ kiểm trên nhánh này đạt 168/168. Nhóm liên quan #606 và Gemini đạt 154/154. Mô phỏng thêm local, staging và benchmark với Google Auth thật, chặn kết nối mạng.
- Ruff đạt. `python -m pytest -q` đạt 4.254 ca, 1 bỏ qua và 7 cảnh báo có sẵn. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với 44 bộ test.
