Refs #894

## P18 · Cấu hình PDF mặc định tắt trên staging

- feat/pdf-import-staging → dev, nền 492789b3a5b1a54166c9bb16120112f99458a143. Dự toán 100–260 dòng.
- Kiểm đồng nhất cờ build và runtime, từ chối cấu hình lệch, giữ khả năng quay lại release cũ. Refs thay cho đóng vì còn nghiệm thu độc lập và staging.
- python3 -m unittest discover -s deploy/staging/tests và job compose. Không bật biến GitHub.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`
- SHA, số dòng và kết quả · ___
