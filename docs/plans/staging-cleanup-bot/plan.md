# FirstFrame Maintenance Bot · Kiểm kê staging

14/12/2026 · [Issue tổng #428](https://github.com/thomasMinh1995/firstframe-ai/issues/428) · [Task 1/6 #429](https://github.com/thomasMinh1995/firstframe-ai/issues/429) · [Mẫu PR](pr-1-body.md)

Feature `feat/staging-cleanup-inventory` → `dev`, từ `origin/dev` tại `5e7d81de774216e933e9002bb080e81ff62b9367`. Dự toán 465 dòng thêm + xóa. Giới hạn 499 dòng tính cả test, workflow và tài liệu.

## Mục tiêu và nghiệm thu

Ổ hệ thống staging từng đầy 100% trong khi ổ dữ liệu chỉ dùng 6%. Cần phát hiện nguy cơ lỗi SCP trước khi gửi gói. Task này chỉ bổ sung kiểm kê `dry-run` bằng Python 3 trong `deploy/staging/cleanup.py` và chạy test trong job Compose. Chưa gắn bước dọn hoặc chặn vào deploy thật.

- Kiểm tra nơi nhận SCP, thư mục release và kho Docker cùng ổ hệ thống, tách biệt với điểm gắn đĩa dữ liệu. Đo byte và inode khả dụng. Không đọc SQLite.
- Cần tối thiểu `max(4 GiB, B + Z + U + 1 GiB)` trống. B là số byte của staging.tar, Z của images.tar.gz, U của luồng docker save trước nén.
- Cảnh báo từ 80% sử dụng. Báo không đủ điều kiện upload khi sử dụng từ 90%, còn dưới 5% inode, thiếu byte hoặc thiếu số đo tin cậy.
- Đối chiếu `current`, `previous`, SHA triển khai, tag, nhãn revision và ID image với container đang chạy hoặc đã dừng. Giữ bản phục hồi, dữ liệu, volume, Caddy và tài nguyên ngoài phạm vi.
- Giải thích từng quyết định giữ, bỏ qua hoặc đề xuất dọn. Thiếu bằng chứng thì không đề xuất xóa. Không thay đổi tài nguyên, không in nội dung cấu hình nhạy cảm hay secret.

## Cách đọc kết quả

Sau khi cài bản đã kiểm duyệt trên staging, tài khoản triển khai có thể chạy `sudo python3 -I /đường/dẫn/cleanup.py --sha <SHA-40> --bytes <B> <Z> <U>` với ba kích thước tính bằng byte. Lệnh chỉ xuất JSON. Mã thoát 0 tương ứng `upload=ready`, 1 là `blocked`, 2 là lỗi đầu vào hoặc sai máy.

`keep` đánh dấu tài nguyên được bảo vệ. `skip` bỏ qua mục không đủ bằng chứng. `review` yêu cầu kiểm tra thêm lịch sử triển khai và tình trạng sử dụng trước khi có thể dọn. Không dùng báo cáo này làm danh sách xóa.

## Kiểm thử và bàn giao

1. Dùng checkout sạch, thư mục tạm và Docker giả cho kiểm kê. Không nạp `.env` của repo. Tắt dotenv và kiểm đích SQLite cách ly cho suite có DB.
2. Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_inventory.py'` ở gốc repo trước và sau sửa. Đỏ khi chưa có báo cáo. Xanh khi phân biệt đúng hai ổ, tính đủ chỗ cho gói lớn, xử lý các biên 80/90%, 4 GiB và 5% inode, giữ an toàn khi thiếu bản dự phòng. Ghi kết quả vào thân PR.
3. Kiểm workflow, chạy toàn bộ test Bot và `bash deploy/staging/smoke.sh` với Docker cách ly. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
4. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Mở PR nháp, tự review và theo dõi CI trên head cuối. Trước squash, kiểm thủ công dung lượng cùng bản dự phòng vì push vào dev có thể kích hoạt staging. Chờ chủ repo xác nhận.

## Ranh giới với các task sau

Mỗi nhánh phụ thuộc bắt đầu sau khi task trước được squash vào dev. Dự toán dưới đây tính cả dòng thêm và xóa.

| Issue | Nhánh | Sau | Phạm vi | Dòng |
|---|---|---|---|---:|
| [#430](https://github.com/thomasMinh1995/firstframe-ai/issues/430) | `feat/staging-cleanup-apply` | #429 | Dọn có khóa và xác minh lại từng mục | 455 |
| [#431](https://github.com/thomasMinh1995/firstframe-ai/issues/431) | `feat/staging-cleanup-deploy` | #430 | Kiểm trước SCP và xử lý sau deploy | 480 |
| [#432](https://github.com/thomasMinh1995/firstframe-ai/issues/432) | `feat/staging-cleanup-actions` | #431 | Lịch và chạy tay trên GitHub Actions | 425 |
| [#433](https://github.com/thomasMinh1995/firstframe-ai/issues/433) | `feat/main-sync-preview` | Độc lập | Phân tích dev và main, chỉ đọc | 390 |
| [#434](https://github.com/thomasMinh1995/firstframe-ai/issues/434) | `feat/main-sync-version` | #433 | Đồng bộ có duyệt và tạo tag | 470 |
