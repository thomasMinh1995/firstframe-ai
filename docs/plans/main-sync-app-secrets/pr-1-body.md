Closes #513. Liên quan #504.

## Nguyên nhân và thay đổi

[Job 154461159575](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50097743123/job/154461159575) dừng trước khi đọc ref vì token rỗng. URL khôi phục cũng rỗng. Workflow gọi giờ truyền đích danh hai secret theo [hướng dẫn GitHub](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows). Chỉ job ghi có môi trường `main-sync`. Nếu thiếu cấu hình, log chỉ nêu tên biến.

Kiểm tra riêng cho thấy `permissions.push` trả về `false` với cả hai token App, trong khi Git trả 403 cho token chỉ đọc và 200 cho token ghi. Bản sửa kiểm tra [phạm vi cài đặt](https://docs.github.com/en/rest/apps/installations#list-repositories-accessible-to-the-app-installation), giới hạn đúng FirstFrame và dùng cùng token cho Git và API. Lần thử `--dry-run` dùng cùng hook và hai ref với giao dịch `--atomic`. GitHub vẫn quyết định quyền ghi theo ruleset tại thời điểm cập nhật.

## Kiểm chứng

- Nền `2137c011a3d34b5fa6ebe3b03428677fab70dbff`. Đã tái hiện các lỗi truyền secret, kiểm tra App và thiếu bước thử quyền trên mã cũ. Đã tái hiện việc Git chọn helper có sẵn bằng cấu hình giả.
- 42/42 ca đồng bộ trên từng bản Python 3.12, 3.13, 3.15 với repo tạm, `GIT_ALLOW_PROTOCOL=file`. Thử riêng bằng Git HTTP cục bộ cho 0 POST khi trả 403 và đúng 1 POST khi được phép. Đã kiểm tra ref bị thay đổi sau lần thử.
- Actionlint đạt cả hai workflow. Kiểm tra YAML và chạy thử với ba tệp của job ghi đạt. Không dùng secret thật trong kiểm thử bản sửa.
- Checkout riêng, không nạp dotenv. Frontend cài từ lockfile bằng `npm ci --offline --no-audit --no-fund`. `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, 40 bộ kiểm thử.
- Diff +220/−16 với tổng 236 dòng, dưới 500 dòng.

## Giới hạn

PR nháp vào `dev`. Không merge, không cấp admin và không chạy publish trên GitHub trong PR này. Chưa xác nhận đường truyền secret bằng một lần ghi thật. Giữ #504 mở để kiểm lại staging, backup, preview và xin duyệt riêng sau khi SHA thay đổi.
