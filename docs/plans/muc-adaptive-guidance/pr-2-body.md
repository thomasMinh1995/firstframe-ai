Refs #22

## Mực chỉ vị trí trong Workspace

`feat/muc-guided-target` → `dev` từ `4a2f53c5ca36161e7d452f1c78034384568c90c2`. Dự toán 270–420 dòng. Giữ #22 mở để nghiệm thu. Bản thử staging theo cờ có sẵn, chưa mở G8a.

- Mực đi theo vùng sáng khi chuyển bước. Khi xem lại kịch bản đã viết, giữ mốc từng phần của tour. Khi chọn **Chỉ chỗ** hoặc **Thực hành**, đặt viền và Mực cạnh đích FirstFrame vừa đưa tiêu điểm đến.
- Giữ vị trí kéo thả. Bỏ chỉ dẫn khi rời đích, bắt đầu nhập hoặc đổi dự án. Không nhận tiêu điểm, không nhận chạm, không tự thao tác. Tôn trọng giảm chuyển động. Nếu thiếu chỗ, ưu tiên đích và thẻ hướng dẫn.
- Dùng lại hình, màu và lời hướng dẫn. Không thêm model, quyền, dữ liệu hoặc bản ghi. Có thể ẩn Mực ngay. Hoàn nguyên riêng PR này nếu chỉ sai đích.

## Kiểm tra

`node tests/muc.browser.cjs` trên Chrome 159 với Playwright và dự án giả. Trước sửa, thiếu Mực bên vùng sáng ở 320, 390 và 1440 px. Lượt đầu còn mất vùng sáng của ô ý tưởng trống và sai mốc khi xem lại. Kiểm thêm bản tắt với `--disabled`, tour khi viết, tour 7 bước, hướng dẫn theo ngữ cảnh và mobile với SQLite tạm.

Đạt 8/8 kiểm Mực sau khi bổ sung ca hẹp 320×524 và 320×470, 4/4 bản tắt, 37/37 tour khi viết, 67/67 tour 7 bước, 4 ca hướng dẫn theo ngữ cảnh. Hồi quy di động 62/62 trước chỉnh hình học thẻ tour. Node 24, pnpm 11. `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt với 64 bộ kiểm frontend. Chi tiết trong [plan](plan.md). Chờ xác minh staging sau khi squash.
