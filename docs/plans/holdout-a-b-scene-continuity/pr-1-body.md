## Thay đổi

- Nếu một cảnh sinh mới hụt điểm cắt, dùng yêu cầu đúng cảnh và trạng thái vào để sửa riêng. Giữ bản đạt, giới hạn số lượt gọi sửa riêng và kiểm lại dàn cảnh theo brief.
- Gắn hành động hoặc âm thanh cuối đúng một lần. Với cảnh có mốc đã qua kiểm tra, Writer giữ diễn tiến đã áp dụng và thêm diễn xuất hoặc thoại trước điểm cắt.

## Đỏ và xanh

Trên `52a9b4c`, sửa riêng cảnh lỗi vẫn trả 422 và Writer chưa dùng nhịp đã duyệt cho kết bằng âm thanh trên dàn cảnh AI. Hai hồi quy qua trên ứng viên sau sửa. Chạy 83 kiểm thử handoff, dàn cảnh, kết phim ngắn, luồng tạo nháp và ngân sách ngữ cảnh. Hai hồi quy bổ sung kiểm góp ý diễn đạt lại mốc và reviewer trích chính điểm cắt đã khớp.

## Kiểm tra

`pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Browser 320/390 px, 48/48 trên SQLite tạm. A/B chấm riêng theo metric v1 và so bản đã lưu với Langfuse. Bằng chứng ca kiểm cuối giữ ngoài Git.

## Phạm vi diff

248 dòng thêm và xóa, gồm code, kiểm thử và plan.

Closes #330
