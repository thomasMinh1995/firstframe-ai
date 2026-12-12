Closes #337

## Phạm vi

- `chore/define-local-staging-benchmark-config` → `dev` tại `f447f79e089362a3f1bd0c4dfd3a6565de1d529c`. Tổng thay đổi 467 dòng.
- Chỉ local tìm dotenv và tự chọn provider. Staging tắt AI trong Compose, kiểm SHA và giữ luồng lưu dữ liệu. Benchmark yêu cầu phiên bản bộ dữ liệu, metric, model và SHA.
- Kèm kế hoạch P0 đã đồng bộ #338, #339, #346, #349, #353, ví dụ runtime và cách cấp khóa riêng. Chưa cấu hình dịch vụ Langfuse hoặc Gemini.

## Kiểm chứng

- Checkout sạch, SQLite tạm và dữ liệu hư cấu. `PYTHON_DOTENV_DISABLED=1 AUTH_MODE=local DATASET_RECORDING=off`.
- Trong backend, chạy `python -m pytest -q tests/test_runtime_profiles.py` trên dev với test mới. 11 lỗi, 2 đạt. Bắt được fallback Ollama, tìm dotenv ngoài local và thiếu thông tin phiên bản.
- Sau sửa, cả 13 đạt. `python -m pytest -q` đạt 1.078, bỏ qua 1, có 7 cảnh báo. Ruff đạt cho runtime, provider factory và test mới.
- Trong frontend, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Browser mobile 320 và 390 px đạt 48/48 với fixture QA.
- `bash deploy/staging/smoke.sh` đạt trên Docker cục bộ với HTTPS, kiểm tắt AI và đọc lại SQLite sau thay backend. Kiểm hai tài khoản thật thuộc #345.
- Kiểm toàn PR bằng `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
