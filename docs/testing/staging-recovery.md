# Phân quyền và khôi phục staging · #345

Ngày 12/12/2026 · [Deploy dev 0a4d84a](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48950527157)

## Bằng chứng trên VM

1. Kiểm trước và sau deploy. Hai image cùng chuyển từ `f447f79` sang `0a4d84a`. Trang chủ và `/health` trả 200 qua HTTPS. Khi không có phiên, `/api/auth/me` trả 401.
2. Tải lại thư viện bằng phiên Google đã có. Dự án QA-152 còn nguyên sau khi thay container. Đĩa dữ liệu vẫn được mount ở `/srv/firstframe-staging/data`.
3. Mở `backend/projects.sqlite3` dưới mount bằng SQLite URI `mode=ro`. Dùng `Connection.backup` vào thư mục tạm riêng, sao chép bản backup sang tệp phục hồi mới và so SHA-256 hai tệp. Kiểm `PRAGMA integrity_check` trên cả hai và đếm dự án có tên bắt đầu bằng QA-152 kèm chủ sở hữu. Không xuất dữ liệu ra ngoài VM.
4. Cả hai lượt đều khớp checksum và trả `ok`, có một dự án QA và 0 dòng trong `draft_runs`. Đã dọn thư mục tạm. Chưa có checkpoint thật để xác nhận phục hồi trên VM.
5. Xác nhận có liên kết `current` và `previous`. Nếu cần quay lại, đối chiếu SHA, schema và snapshot trước khi áp dụng [hướng dẫn rollback](../../deploy/staging/README.md#rollback). Không đổi release đang dùng trong diễn tập này.

## Kiểm hồi quy trên dữ liệu cách ly

Từ backend chạy `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_staging_recovery.py tests/test_authentication.py tests/test_project_ownership.py tests/test_sqlite_recovery.py`.

Dùng hai UID hư cấu và bộ xác minh Firebase giả. Khôi phục sang thư mục mới. Người thứ hai nhận 404 khi đọc, sửa, tải PDF và đọc checkpoint theo ID của chủ dự án. Chủ dự án đọc, sửa được và tải đúng PDF. Checkpoint được giữ, lượt chạy cũ chuyển sang interrupted khi mở bản phục hồi. Revision và trạng thái nguồn vẫn nguyên vẹn.

## Hai phiên Google thật

Trên release `0a4d84a`, tài khoản A thấy dự án QA-152. Sau đăng xuất, B đăng nhập qua Google, mở đúng URL thư viện chứa mã dự án A và tải lại. B chỉ thấy thư viện trống. Đăng nhập lại bằng A, dự án vẫn hiện. Không lưu tên, email, mã dự án hoặc phiên trong báo cáo.

Log của B xác nhận xác thực và tải danh sách thành công. Giao diện không gọi API chi tiết cho dự án không có trong danh sách. Vì vậy không thể suy ra mã HTTP của thao tác ghi hoặc tải PDF qua URL trực tiếp từ phép thử này. QA-152 chỉ có brief.

## Phần còn phải kiểm trên staging

Dùng hai tài khoản Google thường. Tạo riêng dự án hư cấu có bản kịch bản được chọn. Ghi kết quả đọc, sửa, tải PDF của chủ dự án. Xác nhận tài khoản kia không thấy dự án và bị chặn khi truy cập trực tiếp. Đối chiếu revision sau thử. Lặp lại phục hồi với checkpoint đã lưu. Chỉ lưu ảnh đã che thông tin đăng nhập. Không dùng kết quả của fixture thay cho bước này.
