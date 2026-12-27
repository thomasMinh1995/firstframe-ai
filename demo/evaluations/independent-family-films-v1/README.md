# Biên nhận kiểm cuối độc lập · #367

[Manifest](manifest.json) · [SHA-256](SHA256SUMS) · [Kế hoạch](../../../docs/plans/seal-independent-family-film-holdouts/plan.md)

Bộ này tách khỏi sáu ca hồi quy, A/B cũ và nhóm đo thời lượng. Hai brief mới được soạn cho bước 12, chưa đưa vào sản phẩm, tinh chỉnh hay chấm thử. Trong bước 13–17 chỉ kiểm toàn vẹn. Không đưa dữ liệu vào trình nạp ca, ví dụ, prompt, log hay trace.

Mỗi ID ngẫu nhiên nhận hai checksum trên byte đã mã hóa. Một phần chỉ chứa tiêu đề, ý tưởng, ràng buộc và ngôn ngữ trả lời. Phần đáp án chứa ID, checksum bản mã brief tương ứng, phiên bản, thời lượng, mục tiêu, mốc từng cảnh, căn cứ và giới hạn sáng tạo. Thứ tự ID được xáo trước khi niêm phong.

## Kiểm mà không mở

1. Ở checkout tin cậy, từ thư mục này chạy `shasum -a 256 -c SHA256SUMS`. Lệnh này chỉ kiểm biên nhận công khai.
2. Trên máy QA, từ `backend/` chạy `python -m scripts.family_holdouts "$QA_VERSION_DIR"`. Biến này trỏ tới thư mục bản mã của đúng phiên bản ngoài Git. Lệnh chỉ cần biên nhận và bản mã. Không cấp đường dẫn thư mục khóa.
3. Yêu cầu mã thoát 0 và `independent-v1 · 2/2 verified`. Dừng nếu thiếu tệp, sai quyền, sai phiên bản hoặc checksum, có tệp thay thế hay có dấu hiệu đã mở. Không tạo lại ca để thay bằng chứng hỏng.

## Bàn giao QA

- Hàm `seal` nhận hai hồ sơ trong bộ nhớ, từ chối ghi vào cây Git hoặc ghi đè. Mỗi phần dùng khóa Fernet riêng. Thư mục phiên bản giới hạn 0700 và tệp 0400. Bảo quản khóa tách khỏi bản mã. Mất khóa sẽ không mở được dữ liệu.
- `sealed.json` ghi sự kiện đầu tiên ngoài Git, thời điểm UTC và checksum manifest. Giữ nhật ký này. Trước lần mở ở bước 18, QA phải lưu riêng biên nhận khóa cấu hình và ghi sự kiện mở độc quyền. Có sự kiện mới thì phiên bản này không còn được xác nhận ở trạng thái niêm phong.
- Công cụ chỉ xác minh tính toàn vẹn tại lúc kiểm. Nó không chứng minh lịch sử truy cập của người có quyền đọc khóa. Chưa có lệnh mở, tích hợp chấm hay gửi yêu cầu thật trong bước 12. Khi mở ở bước 18, chỉ chuyển bốn trường brief vào ứng dụng. Không cho quy trình sinh đọc đáp án.
- Kiểm thử CI tự tạo hồ sơ giả trong thư mục tạm, bao gồm thử khôi phục trên dữ liệu giả. Không sao chép kho thật vào CI.
