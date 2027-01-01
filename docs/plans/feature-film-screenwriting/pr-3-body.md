Refs #353
Refs #725
Refs #801

## Đồng bộ G0 sau #964

- Ghi cấu hình nghiệm thu cho sáu ca, tách thử nghiệm #961 và #964 khỏi luồng mặc định. Giữ hai cờ tắt và kiểm nháp theo quy tắc 35 trước khi đo trên quy tắc 36.
- Ghi đúng điểm dừng ca 06 sau #962 và phạm vi 6.204 kiểm thử. Sửa tiêu đề P0 thành 01–16 và bốn liên kết tương đối trong tài liệu PR.
- Giữ lịch sử P31, P35–P37 và điều kiện chuyển bước. G0, G1 chưa đạt. G2 và pilot chưa mở.

## Kiểm tra

Nhánh `docs/muc-g0-policy-36` vào `dev`, nền `599ff3cbc2a9bf249f3ff7f35b679e2cdf0f148a`. Dự kiến dưới 120 dòng. Chỉ Markdown. RED/GREEN không áp dụng. Không gọi model, đổi cờ, triển khai code hoặc chạy nghiệm thu thật.

- Đối chiếu phiên bản, bằng chứng phát lại, liên kết, điểm neo, cấu trúc bảng và dữ liệu lịch sử.
- Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Giới hạn 499 dòng thêm và xóa.
