## Thay đổi

- Kiểm điểm cắt hành động và âm thanh theo yêu cầu trong brief đã lưu, từ dàn cảnh đến lúc mở Writer. Luồng tạo bản nháp tự động áp dụng cùng bộ kiểm khi tiếp tục từ checkpoint.
- Dàn cảnh gửi nhịp cuối về đúng cảnh. Góp ý dựa vào câu nguồn và dẫn chứng, còn lượt sửa giữ prompt và ngôn ngữ ban đầu.

## Đỏ và xanh

Trên `bad5fbf9`, mốc chạm sau đó có thêm phản ứng vẫn mở được Writer và kiểm tra đọc nhầm thao tác hai người cùng làm. Sau sửa, `test_outline_cut_handoff.py` qua cả ca đúng và ca trượt. `test_draft_runs.py` kiểm snapshot tiếp tục dừng trước khi gọi Writer.

## Kiểm tra

Pytest backend. `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Browser 320/390 px qua SQLite tạm, 48/48. Kiểm toàn bộ diff giữa nhánh này và `dev`. Ca A thật bị chặn ở dàn cảnh khi còn sai mốc, để #330 xử lý và nghiệm thu A/B.

## Phạm vi diff

204 dòng thêm và xóa, gồm code, prompt, kiểm thử và plan.

Closes #329
