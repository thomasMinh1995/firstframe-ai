Closes #509

## Nguyên nhân và cách sửa

Một lượt nhập có thể đọc đánh giá trước khi lượt kia ghi xong, rồi thấy lịch sử mới ở lần đọc tiếp theo. Preview vì thế báo thiếu đánh giá và import trả 409 cho cùng một gói.

- Dùng một giao dịch đọc cho nội dung đã nhập, nhánh, đánh giá và lịch sử. Nếu chưa có kho, dùng SQLite trong bộ nhớ để không tạo tệp khi preview hoặc từ chối.
- Kiểm tra lại dưới `BEGIN IMMEDIATE` trước khi ghi. Xung đột thật vẫn cần người dùng chọn. Giữ nguyên rollback, định dạng gói và mã HTTP.
- [Kế hoạch và cách kiểm tra](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/concurrent-dataset-import/docs/plans/concurrent-dataset-import/plan.md). Không đổi UI hoặc quy trình đồng bộ.

## Bằng chứng

- [CI trên dev](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50083079101/job/154408782061) trượt ca nhập trùng. Trên `af2e05b`, cả bốn ca ép thứ tự đọc và ghi đều đỏ, ca xung đột thật đã xanh.
- Sau sửa, 5/5 ca mới đạt. Khi thử riêng 20 lượt với bốn yêu cầu đồng thời, cả 80 phản hồi là 200. Mỗi lượt chỉ thêm ba mẫu. Hai tiến trình riêng cũng đạt. Với nhận xét khác nhau, một lượt được chấp nhận và lượt còn lại nhận 409.
- Từ backend, `python -m pytest -q tests/test_dataset_*.py tests/test_demo*.py tests/test_sqlite*.py` đạt 77/77. Toàn bộ `python -m pytest -q` trên SQLite tạm đạt 4.175 ca, 1 bỏ qua, 7 cảnh báo. Ruff check và format đạt trên 5 tệp Python.
- Từ frontend, `npm ci --offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 40 bộ. Đã bỏ thay đổi do Next.js tự sinh.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` gồm 7 tệp, 157 dòng thêm, 62 dòng xóa. Tổng 219/499.
