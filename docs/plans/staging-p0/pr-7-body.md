Closes #343

Dựng phép thử lặp lại cho riêng `outline_cut_review` từ ba request đã lưu, độc lập với bước sinh dàn cảnh.

- Nhánh `qa/replay-outline-review-benchmark` → `dev` từ `a0e0471db4c876a013ea5661e52a3c55f1446823`. Tổng 470 dòng thêm và xóa.
- `python -m pytest -q tests/test_outline_replay.py` trượt 28 ca trên dev vì thiếu module. Bản đầu trượt thêm kiểm tra bốn vị trí có thể chứa trường QA và định dạng cảnh đối chứng. Sau sửa đạt 28/28, cùng metric và trace đạt 93/93.
- Kiểm chín mã băm đầu vào, prompt, schema và giữ timeout 180 giây. Tái lập 15/15 kết quả đã lưu, 12 phản hồi đúng schema, không có cảnh báo nào vừa đúng lỗi vừa qua bộ kiểm dẫn chứng. Mẫu đối chứng có phản hồi mô phỏng và được báo riêng.
- `python -m pytest -q` đạt 1251, bỏ qua một ca lịch sử. SQLite tạm, tắt dotenv. Hai CLI chạy được với dữ liệu hư cấu. Adapter qua HTTP mô phỏng đạt 4/4, gồm lỗi 429 và sai schema. Không gọi model hoặc lưu mẫu thật vào Git.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, 37 bộ frontend và 48/48 ca mobile.
