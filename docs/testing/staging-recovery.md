# Phân quyền và khôi phục staging · #345

Ngày 12/12/2026 · [Deploy dev 0a4d84a](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48950527157)

## Đăng nhập và máy chủ

Trước và sau deploy, hai image chuyển từ `f447f79` sang `0a4d84a`. Trang chủ và `/health` trả 200 qua HTTPS. Khi không có phiên, `/api/auth/me` trả 401. QA-152 vẫn mở được sau khi thay container. Persistent Disk được mount ở `/srv/firstframe-staging/data`.

Lượt đầu chỉ kiểm danh sách. Người B mở URL thư viện có ID dự án QA-152 của A nhưng giao diện không gửi yêu cầu chi tiết khi mục đó không có trong danh sách. Dự án chỉ có brief. Vì vậy cần kiểm riêng API trên một mẫu có bản PDF được chọn.

## Kiểm trực tiếp hai tài khoản Google thường

1. Dùng bản dựng QA tạm từ dev trên loopback. Giữ nguyên `AuthGate`, `googleAuth` và `authenticatedFetch`. Chuyển tiếp các đường dẫn xác thực và dự án tới đúng máy staging qua HTTPS. Firebase đã cho phép localhost. Không đổi CORS, quyền hoặc giao diện triển khai. Không ghi token, email, ID dự án hay nội dung riêng vào hồ sơ.
2. Đăng nhập bằng A. Xác nhận `/api/auth/me` trả 200 và `is_admin=false`. Tạo riêng QA-345. Lưu hai phiên bản Story Plan bằng `PUT` với `save_mode=checkpoint`. Tạo dàn cảnh từ bản hiện hành, lưu một cảnh, mở kịch bản, sửa các khối và chọn bản hiện hành. Đọc lại và tải PDF từ bản chọn.
3. Đăng xuất và đăng nhập bằng B có UID khác, cũng không phải admin. Dùng lại URL dự án, revision và URL bản chọn của A trong bộ nhớ. Thử đọc, lưu bằng dữ liệu hợp lệ và tải PDF. Chỉ dùng dữ liệu hư cấu của QA-345.
4. Đăng nhập lại bằng A. Đối chiếu revision, mã bản chọn và SHA-256 của nội dung PDF với lượt đầu. Đăng xuất và dừng giao diện QA.

| Phép kiểm | A | B | A mở lại |
| --- | --- | --- | --- |
| Thư viện | 200 trước khi tạo mẫu | 200, không có mẫu | Đọc lại trực tiếp |
| GET dự án | 200 | 404 | 200 |
| PUT lưu | Bốn lần 200 | 404 | Revision vẫn là 7 |
| GET PDF đã chọn | 200, 37.493 byte | 404 | 200, cùng SHA-256 |

Log backend của đúng mẫu xác nhận các mã trên. Đây là mẫu thủ công khi AI tắt. Phép kiểm không đo chất lượng kịch bản tự sinh.

## Diễn tập SQLite trên VM

Chạy công cụ [staging_recovery.py](../../backend/scripts/staging_recovery.py) trên VM bằng Python 3 với quyền đọc tệp nguồn. Kiểm đúng mount, release và SHA-256 của script trước khi chạy. Thay tên mẫu và revision cho từng đợt. Mẫu phải có tên duy nhất bắt đầu bằng QA-345 và bản đã chọn khớp bản hiện hành.

```sh
python3 -I staging_recovery.py /srv/firstframe-staging/data/backend/projects.sqlite3 'QA-345 · Hộp cơm · 12-12-2026' 7
```

- Nguồn mở bằng SQLite URI `mode=ro`. Dùng `Connection.backup` rồi phục hồi sang tệp riêng trong thư mục tạm. So SHA-256 hai tệp, `PRAGMA integrity_check` và bản ghi đầy đủ của mẫu, kể cả chủ sở hữu. Dọn bản sao khi kết thúc. Không dùng thao tác này thay cho backup lưu dài hạn.
- Kết quả thật trên VM là `ok`, hai checksum khớp, bản ghi khớp, revision 7, một mốc Story Plan, một mốc kịch bản và một bản chọn. Các mốc được tạo bằng thao tác lưu thủ công.
- Đã kiểm hai liên kết `current`, `previous`, cấu hình Compose và nhãn revision của cả hai image ở mỗi bản. Không đổi release. Khi cần phục hồi thật, kiểm schema và snapshot trước khi dùng [quy trình rollback](../../deploy/staging/README.md#rollback).

## Hồi quy cách ly

Từ backend chạy `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_staging_recovery.py tests/test_authentication.py tests/test_project_ownership.py tests/test_sqlite_recovery.py`.

32 kiểm thử đạt. Với SQLite riêng và bộ xác minh giả, kiểm thêm checkpoint `draft_runs` khi tiến trình bị ngắt. Lượt chạy được phục hồi ở trạng thái `interrupted`, giữ nguyên bản đang viết và chặn UID khác. Chưa có lượt AI thực trên VM để kiểm khôi phục tự động. Đối chiếu lại khi chạy #352.
