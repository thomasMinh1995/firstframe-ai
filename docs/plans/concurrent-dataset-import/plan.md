# Sửa lỗi 409 khi nhập cùng gói dataset

[Issue #509](https://github.com/thomasMinh1995/firstframe-ai/issues/509) · Fix · [Một PR](pr-1-body.md) từ `fix/concurrent-dataset-import` vào `dev`. Mốc kiểm tra `af2e05b53bfdab017fe41e46232b869dd7fd42ee`, dự kiến 140–260 dòng thêm và xóa, tối đa 499. Không thay đổi main, môi trường staging, API hoặc định dạng gói.

## Hiện tượng và mục tiêu

[Backend CI](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50083079101/job/154408782061) đã nhận 200 và 409 cho hai lượt nhập cùng gói. Khi đọc đánh giá và lịch sử bằng hai kết nối, một lượt có thể thấy lịch sử do lượt khác vừa ghi nhưng chưa thấy đánh giá đi kèm. Mỗi lần kiểm tra cần dùng cùng một trạng thái SQLite cho mẫu gốc, nhánh, đánh giá và lịch sử. Tệp JSON/JSONL trên đĩa vẫn được đọc lại trước khi ghi.

## Trình tự và nghiệm thu

1. RED trên dev. Tách môi trường, tắt dotenv, dùng fixture demo giả và SQLite mới theo từng test. Chặn một lượt sau khi đọc đánh giá, nhập xong cùng gói ở lượt kia rồi cho đọc tiếp. Chạy từ backend với `python -m pytest -q tests/test_dataset_bundle.py::test_import_during_bundle_inspection`. Kỳ vọng tái hiện 409 hoặc xung đột giả khi preview. Không dùng sleep hay sửa giá trị đọc.
2. GREEN. Dùng một giao dịch đọc cho mỗi lần kiểm tra và không tạo kho nếu chưa có dữ liệu. Giữ kiểm tra lại trong `BEGIN IMMEDIATE` trước khi ghi. Hai lượt nhập gói giống nhau cùng trả 200, tổng cộng chỉ thêm ba mẫu, giữ lịch sử. Gói khác nội dung vẫn bị chặn 409. Không tự thử lại hoặc nới điều kiện kiểm tra.
3. Chạy lại ca mới và ca gốc, các test về xung đột, token cũ, rollback, không tạo kho khi từ chối rồi kiểm backend. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend đã cài bằng npm ci theo lockfile. Kiểm tra toàn bộ diff, tự review PR nháp và theo dõi CI đến khi xanh.

## Kết quả thực hiện

- RED trên `af2e05b` với cùng mã kiểm thử. Hai ca import nhận 409 thay vì 200. Hai ca preview báo có lịch sử nhưng thiếu đánh giá. Ca đối chứng với hai nhận xét khác nhau đã đạt ngay từ đầu.
- GREEN sau sửa. `python -m pytest -q tests/test_dataset_bundle.py::test_import_during_bundle_inspection tests/test_dataset_bundle.py::test_concurrent_imports_keep_the_winning_review` đạt 5/5. Hai lượt nhập cùng gói thêm lần lượt 3 và 0 mẫu. Gói có nhận xét khác vẫn nhận một 200, một 409. Đối chiếu gói xuất lại xác nhận toàn bộ mẫu và lịch sử khớp với bản đã nhận.
- Đọc cùng một kết nối trong giao dịch SQLite. Nếu chưa có tệp, dùng SQLite trong bộ nhớ cho lần kiểm tra đầu để không tạo kho. Khi nhập, mở lại kho thật và kiểm tra trong giao dịch ghi. Chế độ WAL chỉ dùng trong test để ép thứ tự đọc và ghi, không thay đổi cấu hình lưu trữ.
- Kiểm tra thêm trong thư mục tạm với Python 3.13.14. Dùng rào đồng bộ cho bốn yêu cầu mỗi lượt, 20 lượt xen kẽ kho trống và kho có sẵn. Cả 80 phản hồi là 200, mỗi lượt chỉ thêm ba mẫu, bản xuất lại khớp. Hai tiến trình độc lập cũng cho kết quả 3 và 0 trên cả hai loại kho.
- Không gọi AI hoặc dùng dữ liệu thật. Tắt dotenv, dùng fixture giả có đánh giá và lịch sử. Giữ cách ly SQLite, tách dữ liệu từng ca. Giữ nguyên API HTTP và các quy tắc [xử lý xung đột](../../datasets.md).
- Từ backend, `python -m pytest -q tests/test_dataset_*.py tests/test_demo*.py tests/test_sqlite*.py` đạt 77/77. Toàn bộ `python -m pytest -q` trên SQLite tạm đạt 4.175 ca, 1 bỏ qua, 7 cảnh báo. Ruff check và format đạt trên 5 tệp Python.
- Từ frontend, `npm ci --offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 40 bộ. Đã bỏ thay đổi do Next.js tự sinh.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` gồm 7 tệp, 157 dòng thêm, 62 dòng xóa. Tổng 219/499.
