## Bước Lưu của tour bảy bước

Closes #625

- Giữ nút và viền tiêu điểm trong thẻ sau xoay, cho phép cuộn đọc tiếp.
- Đo lại sau khi chuyển vùng làm việc để hiện lịch sử và mục đang chọn bên dưới thanh ghim.
- Ghim Tiếp tục hướng dẫn trong lịch sử và dàn cảnh, giữ đúng dự án và bước 7/7.

## Kiểm chứng

- Trước sửa, Chrome trên dc390f6 che nút sau xoay, cuộn lịch sử ra ngoài màn hình và mất thanh tiếp tục. Sau sửa, 64/64 ca tour, hướng dẫn theo ngữ cảnh và 8 ca tiếng Anh của #625 đều đạt trên API mô phỏng. Có kiểm tra ở 1280 × 720, 320 × 568, 390 × 844 và 320 × 260, dùng bàn phím và chạm.
- Từ frontend chạy pnpm typecheck, pnpm lint, pnpm test (46 bộ), pnpm build và git diff --check. Từng kiểm tra đã đạt. Có lần lặp quá hạn gọi pnpm và tải Workspace trong bộ tiếng Anh. Kiểm lại toàn bộ trên CI, gồm cả kịch bản mobile.
- Chi tiết và số đo trong `docs/plans/tour-save-625/plan.md`. Tổng thay đổi 220 dòng.
