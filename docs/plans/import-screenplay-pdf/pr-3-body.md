Refs #894

## P03 · Đọc VNI theo cụm chữ

- feat/pdf-import-vni → dev, nền afef82fd98a6dfd59501ec0d350dd405e1f829ea. Dự toán 250–390 dòng.
- RED/GREEN · `node tests/pdf-vni.cjs` trong frontend cách ly. Đỏ khi thiếu bộ chuyển mã, xanh khi giữ Unicode và nhận diện VNI, đổi lại được.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- SHA, số dòng và kết quả · ___
