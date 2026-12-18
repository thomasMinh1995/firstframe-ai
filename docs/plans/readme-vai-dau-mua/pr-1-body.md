## Hướng dẫn viết cảnh bếp trong Vải đầu mùa

Closes #552

`docs/readme-vai-dau-mua` → `dev` · [Plan](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/readme-vai-dau-mua/docs/plans/readme-vai-dau-mua/plan.md)

- Kết hợp hướng dẫn song ngữ, diễn giải đoạn dàn cảnh mà GIF rút gọn, cách nhập nhân vật, sửa thoại, lưu và chọn bản tải PDF.
- Giữ GIF dev, tour 7 bước và thiết lập xác thực local. Ghi rõ phiên bản công cụ theo CI.
- Tài liệu thuần túy nên RED/GREEN không áp dụng. Không thay đổi UI, backend, quyền ghi hoặc workflow.

## Kiểm chứng

- Baseline `87b05b1e2c3c261e1d1566f2a0344d8eab1421de`. Hai bản cùng sáu bước. Đã kiểm 20 nhãn, tám liên kết, bản hiển thị GitHub Markdown và cú pháp hai khối lệnh bằng `bash -n`. `git hash-object` xác nhận GIF giữ nguyên blob `fd36c73b9715e601444fef309e698fc30b22f4df`.
- Worktree cách ly trên macOS, Node.js 26.0.0, npm 11.12.1, pnpm 11.13.1. Trong `frontend/`, chạy `npm ci --no-audit --no-fund --prefer-offline` rồi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đạt 42 bộ test, kiểm tra kiểu, lint và build.
- `git diff --check origin/dev...HEAD` đạt. `git diff --numstat origin/dev...HEAD` ghi nhận 73 dòng thêm, 32 dòng xóa, tổng 105 dòng.
