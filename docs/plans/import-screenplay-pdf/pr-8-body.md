Refs #894

## P08 · Workspace nhận dữ liệu phim dài

- feat/screenplay-long-client → dev, nền 810c485589e834b2208282cc54dc2ec97f012c84. Dự toán 160–310 dòng.
- `node tests/screenplay-contract.cjs "$OUT"` sau biên dịch TS như scripts/test.cjs. Đỏ khi guard bỏ snapshot 94 cảnh. Xanh khi nhận nguồn PDF hợp lệ và từ chối sai phiên bản.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm mobile và browser trên fixture CI.
- SHA, số dòng và kết quả · ___
