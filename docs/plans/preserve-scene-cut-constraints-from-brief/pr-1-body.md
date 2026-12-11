## Thay đổi

Bàn giao chỉ dẫn nguyên văn theo số cảnh từ bản nguồn tác giả đã chọn. Giữ thứ tự hành động và trạng thái khi cắt dù Story Plan không nhắc lại.

## Đỏ và xanh

Trên dev `c222dbf`, endpoint trả 200 nhưng request thiếu chỉ dẫn nhóm theo cảnh. Sau sửa, 8 test handoff đạt trên cùng kỳ vọng.

## Kiểm tra

SQLite và dataset trong thư mục tạm, dotenv tắt. Backend 1.039 đạt, một bỏ qua. `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Browser mobile 48/48 tại 320 và 390 px.

## Phạm vi diff

87 dòng thêm và xóa so với origin/dev.

Closes #328
