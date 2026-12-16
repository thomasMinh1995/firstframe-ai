## Rà soát theo cảnh với Gemini và kiểm đủ từng khối

Refs #470 · `fix/batch-gemini-screenplay-review-by-scene` → dev `95994d2b4b4e96372032cd00cc0d7731e645b72c` · Dự toán 425 dòng.

Gemini rà trọn cảnh trong một yêu cầu khi vừa trần. Cảnh dài được chia nhóm tối đa 20 đoạn, giữ ngữ cảnh hai bên chỗ nối. Kiểm toàn bộ kích thước trước khi gửi. Ghép theo đúng mã cảnh và thứ tự đoạn, đối chiếu dẫn chứng với nguyên văn, chỉ lưu sau khi đủ kết quả. Giữ ưu tiên lựa chọn tác giả, trần 24 lần và thời hạn 60 giây chung. Provider khác vẫn dùng từng đoạn.

- `python -B -m pytest -q tests/test_gemini_scene_review.py` · Đỏ 29/33 bài trên nền cũ. Sau sửa đạt 33/33 và 275/275 bài liên quan. Đã kiểm phản hồi qua HTTP giả lập, API lưu kết quả, nhóm lỗi, giới hạn và dùng lại khi thử tiếp.
- `python -B -m pytest -q` · Backend đạt 3.268 bài, bỏ qua 1 bài lịch sử. Checkout sạch, tắt dotenv, SQLite và dataset tạm.
- Đối chứng ngoại tuyến trên đúng 30 khối cũ. Để rà đủ bốn cảnh cần 30 yêu cầu trước sửa và 4 sau sửa. Trùng 30/30 về thứ tự, văn bản, loại và người nói. Lượt cũ thực tế chỉ gửi 15 khối do chạm trần. Đo số lần gửi mới theo từng trace sau triển khai.
- `npm ci` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt. Chrome với fixture ở 320 và 390 px đạt 50/50.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` · 471 dòng thay đổi, thêm 418, xóa 53. Đối chiếu lại trên GitHub trước khi squash.
- Chờ nghiệm thu staging trước khi dùng `Closes #470`. Giữ Gemini không gắn billing.
