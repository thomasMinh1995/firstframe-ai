Refs #892

## Bật thử Nhập kịch bản trên staging

- `fix/import-staging` → `dev`, nền `b6c86e54d10495dbadbfe61318755785efe1a369`, sau #887. Dự kiến 120–230 dòng.
- Một biến cho UI khi build và API khi chạy. Kiểm release khớp cờ hoặc rollback, giữ nguyên các thiết lập AI và đăng nhập.
- Trên checkout cách ly chạy `python3.13 -B -m unittest discover -s deploy/staging/tests`. Job Compose trên GitHub chạy `bash deploy/staging/smoke.sh` vì Docker local đang tắt. Đỏ khi biến không được truyền và probe bỏ qua cấu hình sai. Xanh khi truyền đúng, bắt lệch và quay về được bản cũ.
- Kiểm `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, Playwright import với SQLite tạm. Không dùng DB thật hay gọi AI.
- Số dòng và bằng chứng · ___
- Sau squash kiểm workflow Staging trên đúng SHA, trạng thái HTTPS và giao diện trước khi đóng issue. Để tắt, đặt biến staging false và chạy lại workflow Staging cho dev hiện hành.
