# PR 20 · Đánh giá G2, xác nhận và ghi quyết định

Closes #751 · [Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`docs/qwen-g2-results` → `dev` · Sau khi squash PR 19 · Nền thực hiện `ad101f858a8c2a8a0bab3301506ca481e2c7c19c`. [Báo cáo, dữ liệu tổng hợp và quyết định](../../evaluations/qwen-writing-g2/README.md) · [PR 18](pr-18-body.md) · [PR 19](pr-19-body.md)

- Chỉ tài liệu. Không áp dụng RED hành vi. Chạy bộ chấm khóa PR 4 trên 6 gói, 288 lượt. Đối chiếu mã băm từng bước, hai lịch đảo, 12 bảng, điều kiện theo hướng, phân xử và số lần gửi. Tách dữ liệu kín khỏi Git.
- Kiểm lại từ CSV và liên kết tương đối. Chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Xem số dòng, kiểm thử, review, CI và SHA trong PR liên kết #751.
- Cả hai cấu hình trượt. Giữ mặc định tắt. Nếu cần đính chính, lưu phiên bản mới kèm lý do và giữ lại số cũ.
