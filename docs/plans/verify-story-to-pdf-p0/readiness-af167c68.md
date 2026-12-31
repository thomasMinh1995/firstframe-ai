# Dung lượng staging và điều kiện nghiệm thu #353

Ngày 30/12/2026, giờ Việt Nam. **Đã triển khai af167c68, còn 5,84 GiB trống. Chưa xác nhận Gemini phục hồi.** Tiếp theo [lần kiểm sau #917](readiness-031ec0d8.md). Không chạy nghiệm thu #353, không gửi yêu cầu sinh nội dung hay thăm dò Gemini và không thay đổi billing.

## Xử lý dung lượng

Áp dụng [quy trình vận hành staging](../../../deploy/staging/README.md) và [kế hoạch khôi phục](../staging-capacity-recovery/plan.md). Đã xác nhận máy, mount dữ liệu riêng, hai bản được ghim, timer, công cụ bảo trì, trạng thái sổ, dung lượng và inode. Hai bản ghim trước triển khai trỏ đến hai thư mục khác nhau của cùng SHA. Không có tệp đã xóa còn mở chiếm chỗ. Kiểm kê thấy ba cặp image cần giữ, không có ứng viên dọn tự động.

- Trước can thiệp, phân vùng hệ thống còn 3,65 GiB, dưới mức bắt buộc 4 GiB. Journal chiếm khoảng 1,5 GiB gồm tệp đang ghi. Không xóa journal, không dùng lệnh Docker prune, không sửa sổ hoặc đụng đĩa dữ liệu.
- Chỉ nén sớm bản syslog đã xoay ngày 27/12 UTC, không có tiến trình mở. Giữ chính sách xoay hằng tuần với bốn bản lưu. Đã thử một vòng xoay cô lập và xác nhận dữ liệu mẫu còn đủ. Không đổi cấu hình hệ thống.
- Dưới khóa bảo trì, tạo bản nén riêng trên tmpfs và kiểm SHA-256 của nội dung giải nén. Đọc lại bản gzip ở thư mục log, giữ chủ sở hữu, nhóm, quyền 0640 và mốc sửa đổi. Chỉ gỡ bản chưa nén sau khi đối chiếu nội dung và kiểm tra lại tệp không bị mở hay thay đổi. Kiểm tiếp sau khi thay. Không đưa nội dung log ra khỏi VM.
- Kích thước giảm từ 1.014.978.996 xuống 43.317.023 byte, tiết kiệm khoảng 927 MiB. Maintenance Bot đo lại 4.890.988.544 byte trống (4,55 GiB), không còn điều kiện chặn. HTTPS trả 200, 200, 401 đúng kỳ vọng cả trước lẫn sau khi nén. Khi cần đọc lại, dùng luồng giải nén gzip, giữ nguyên bản lưu. Nếu cần phục hồi tệp thường, kiểm đủ chỗ, tình trạng xoay và khóa trước, giải nén vào tệp riêng và kiểm SHA-256 trước khi chuyển.

## Phiên bản và QA ngoại tuyến

[Import #918](https://github.com/thomasMinh1995/firstframe-ai/pull/918) đã chứa #917. Khi kiểm tra SHA trước khi chạy lại, [#919](https://github.com/thomasMinh1995/firstframe-ai/pull/919) vào dev, kích hoạt [lượt triển khai tự động](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52715670837) ở `af167c68`. Không chạy lại bản cũ. Hai nhánh cục bộ được giữ nguyên. Dev local đang có chỉnh sửa trùng đường dẫn, nên dùng worktree sạch theo SHA trên GitHub.

Đã khóa lại bộ kiểm cục bộ theo thay đổi chính sách hành động phiên bản 33 và hướng dẫn đối chiếu thẻ nguồn của Critic. 306 kiểm thử backend liên quan đạt. Dùng SQLite tạm và chặn mạng, kiểm 6/6 đầu vào, 16 tệp prompt, 6 kiểm thử chính sách và bộ đối chứng nguồn gồm 6 mẫu hợp lệ cùng 55 mẫu sai. Chưa tạo dự án nghiệm thu hoặc cấp quyền gửi yêu cầu mô hình.

## Kết quả triển khai

[CI dev](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52715670998), [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52715670952) và [job triển khai](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52715670837/job/163149514731) thành công. Lúc 16:08, GitHub xác nhận `install_rc=0`, `rollback=none`, `deploy=success`.

Kiểm VM qua IAP xác nhận cả hai container chạy `af167c68`, backend healthy, nhãn khớp. Dấu kiểm mã ứng dụng và workflow khớp bộ QA ngoại tuyến. Trạng thái Gemini Developer dùng `gemini-3.5-flash-lite`, timeout 180 giây và trần 16 lượt. Các cờ tracing đang bật, chưa gửi trace mới để kiểm đích. Đối chiếu HTTPS sau triển khai cho /health, / và /api/auth/me lần lượt được 200, 200 và 401 khi chưa đăng nhập.

Bước dọn tự động sau cài đặt đã thu hồi bản cũ `9b0d8481` theo chính sách. Cảnh báo dung lượng trong quá trình cài đã hết. Cảnh báo bản build lặp liên quan SHA dự phòng được bảo vệ, đã đối chiếu và giữ nguyên. Tại lần kiểm cuối còn ba cặp image có tag cho bản hiện tại, `4abdf1d2` dự phòng và `bcf7de1e`. Sổ bảo trì rảnh, timer khớp phiên bản. Dry-run đầy đủ báo ok, không có mục bị chặn hoặc cần dọn. Phân vùng dùng 68%, còn **5,84 GiB** (6.273.269.760 byte). Bản syslog nén vẫn giải nén khớp SHA-256.

## Quyết định với #353

**Chưa chạy nghiệm thu.** Tại 16:09:12, Cloud Monitoring chưa ghi nhận yêu cầu GenerateContent trong kỳ mới từ 15:00. Billing tắt. Ước còn 500/500 lượt miễn phí, cao hơn mức dự phòng 96. Quota dùng chung và số liệu có thể trễ. [Đối chiếu log đã lưu](readiness-031ec0d8.md) cho thấy 8 lỗi 503 trong 41 lượt gần nhất, 4 trong 10 lượt cuối. Lỗi cuối lúc 14:41:29 trên phiên bản cũ. Chưa có phản hồi mới để xác nhận phục hồi. Không suy ra độ ổn định model từ trạng thái HTTPS hoặc CI.

Trước khi chạy, báo người phụ trách, kiểm tra mẫu mới của Gemini trên đúng model, bản đang phục vụ, quota, billing và đích trace. Giữ trần 16 lượt mỗi ca, 96 lượt cả lô kể cả retry. Dừng khi cùng lỗi 503 hoặc 429 tái diễn lần thứ hai trong lô, thiếu bằng chứng, có nguy cơ gửi trùng hoặc môi trường thay đổi. Không gộp điểm lô cũ.
