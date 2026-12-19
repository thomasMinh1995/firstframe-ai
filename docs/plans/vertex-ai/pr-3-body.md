Closes #601

## Đóng gói staging và hướng dẫn chuyển đổi

`feat/staging-gemini-backend` → `dev` · `docs/plans/vertex-ai/plan.md` · `deploy/staging/README.md`

- GitHub Actions xác thực cấu hình trước khi giữ chỗ và gửi gói. Chỉ Developer nhận khóa API. Vertex nhận ID từ secret `VERTEX_PROJECT_ID` để che trong log, nhận `VERTEX_LOCATION` từ variable và dùng ADC trên VM.
- Mỗi release giữ đúng cấu hình trong tệp 0600. Probe kiểm SHA và backend, từ chối cấu hình lẫn hai dịch vụ và hỗ trợ rollback về Developer cũ. Staging mặc định tắt AI.
- Không nâng cấp billing, đổi IAM, bật API, sửa secret, chuyển dịch vụ thật hay gọi model. Trước khi bật Vertex cần kiểm tra quyền hiệu lực của danh tính VM, quota và điều kiện tín dụng.

## Kiểm chứng

Nền `acb2edb`, mã `e256933`, cập nhật theo `dev` ở `31cb414` sau #608 và kiểm lại `1632c4d`. Tổng 331 dòng thêm và xóa. Worktree riêng, không nạp dotenv, SQLite tạm, fixture tổng hợp.

```sh
python3 -m unittest discover -s deploy/staging/tests && bash deploy/staging/smoke.sh
```

- Trên nền cũ có 16 lỗi kể cả các ca con trong 78 test staging. Sau sửa đạt 77 ca, 1 ca chỉ chạy trên GitHub-hosted runner. Kiểm rollback khi backend sai và đọc release cũ thiếu nhãn.
- Sau khi sửa định dạng ID giả, Docker đạt Developer → Vertex → Developer → disabled. Dữ liệu được giữ, trạng thái không lấy ADC hay gọi mạng, frontend và proxy không nhận cấu hình Gemini, log và image không chứa giá trị giả.
- Kiểm riêng năm cấu hình từ installer qua Compose tới image chạy với `--network none`. Cả năm nhận đúng backend và từ chối backend sai. Bash và YAML hợp lệ. Ruff không thêm lỗi so với 14 cảnh báo có sẵn trong hai tệp kiểm thử triển khai.
- Sau #608, kiểm lại Docker và 327 ca kết hợp Gemini, bản nháp, giữ ngôn ngữ và kịch bản đều đạt.
- Backend `python -m pytest -q` đạt 4.265 ca, 1 bỏ qua và 7 cảnh báo có sẵn. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với 44 bộ test.
