# Điều kiện nghiệm thu #353 sau #917

Ngày 30/12/2026, giờ Việt Nam. **Tạm hoãn lô #353** vì bản sửa chưa lên staging và Gemini chưa có bằng chứng phục hồi sau các lỗi 503 lặp. Không gửi yêu cầu sinh nội dung hoặc thăm dò model trong đợt kiểm tra này. Không thay đổi billing, quota hay retry.

## Phiên bản

[PR #917](https://github.com/thomasMinh1995/firstframe-ai/pull/917) đã squash vào [dev 031ec0d8](https://github.com/thomasMinh1995/firstframe-ai/commit/031ec0d840d37357f88bc561dbd0cb3b08111fea) lúc 14:47:36. Cây mã trùng bản PR `31d7c038`. Trước merge, cả bốn job CI đạt. #353, #356 và #801 còn mở khi kiểm sau merge. Không thay đổi nhánh main.

Giữ nguyên các chỉnh sửa dở dang ở dev local `a2de0ba4` vì có bốn đường dẫn trùng. Dùng worktree sạch tại SHA squash. Main local và origin/main cùng ở `180612ad`.

## Triển khai bị chặn

[Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52705945819) và [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52705945831) trên dev đều đạt. [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52705945806/job/163117176940) build thành công nhưng dừng lúc 14:56:07, trước SCP và cài đặt. Phân vùng hệ thống còn 3.919.716.352 byte (3,65 GiB), yêu cầu 4.294.967.296 byte. Thiếu 375.250.944 byte, khoảng 358 MiB. SCP, thư mục bản phát hành và Docker cùng một phân vùng. Còn khoảng 90% inode. Bước dọn tự động không xóa mục nào.

Đọc trực tiếp VM qua IAP. Hai container đang chạy bản cũ `4abdf1d2`, backend healthy. Tag, nhãn, dấu kiểm mã, cấu hình và workflow khớp bản cũ. Hai đường dẫn current và previous khác nhau nhưng cùng SHA. Không lấy kết quả HTTPS cũ làm bằng chứng cho bản mới. Không kiểm dịch vụ Langfuse bằng lượt ghi mới.

Chạy thử Maintenance Bot theo [runbook](../../../deploy/staging/README.md) thấy 0 ứng viên đủ điều kiện dọn. Không coi các image Docker chưa dùng là có thể xóa. [Kế hoạch khôi phục dung lượng](../staging-capacity-recovery/plan.md) yêu cầu kiểm kê và duyệt riêng trước khi xóa. Ưu tiên xác minh log lưu trữ hết hạn và cache hệ thống. Mục tiêu đề xuất 5 GiB trống để có dư địa. Sau khi khôi phục cần đo lại, kiểm tra SHA dev mới nhất và các bản dự phòng rồi mới triển khai lại. Không tăng dung lượng đĩa, không sửa sổ, không xóa log hoặc image trong đợt kiểm tra này.

Tác vụ bảo trì định kỳ kết thúc với mã 1 lúc 15:00:12. Lần kiểm chỉ đọc sau đó lúc 15:01:20 vẫn báo thiếu dung lượng, không có ứng viên dọn. Tổng journal khoảng 1,5 GiB gồm cả tệp đang ghi. Đây không phải số dung lượng chắc chắn có thể thu hồi.

[Lần triển khai tiếp theo](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52707784262/job/163123041676) sau [Import #918](https://github.com/thomasMinh1995/firstframe-ai/pull/918) ở dev `839a65bb` cũng dừng trước SCP, còn 3.919.572.992 byte. Log xác nhận bản hiện hành vẫn là `4abdf1d2`. Không chạy lại job. Bản #918 chứa #917, không đổi mã ứng dụng backend hay prompt. Đã kiểm lại 6/6 đầu vào, cấu hình, 6 kiểm thử chính sách và 55 biến thể sai ngoại tuyến theo SHA này.

## Gemini Developer · gemini-3.5-flash-lite

Đã đọc Cloud Monitoring, Service Usage, trạng thái billing và log gửi đã lưu. Monitoring thống kê mã HTTP ở cấp dự án. Đã kiểm tra cấu hình model trong từng ca và đối soát trace. Bảng dưới đây chỉ dùng để đánh giá đường gọi dịch vụ. Hai lô trên `4abdf1d2` được giữ riêng, không gộp điểm và không dùng để chấm bản sau #917.

| Khoảng quan sát | Lượt | HTTP 200 | HTTP 503 | HTTP 429 |
|---|---:|---:|---:|---:|
| Cửa sổ quota tính đến 14:50:26 | 108 | 94 | 14 | 0 |
| [Lô đầu 14:02–14:04](staging-4abdf1d2.md) | 12 | 10 | 2 | 0 |
| Lô khác đã lưu 14:23–14:41 | 41 | 33 | 8 | 0 |
| 10 lượt cuối thuộc lô thứ hai | 10 | 6 | 4 | 0 |

Hai lô nằm trong số liệu dự án. Từ 14:00, số liệu Monitoring khớp 53/53 lượt được ghi nhận trong hai lô. Trong lô thứ hai, cả sáu ca đều gặp 503. Lỗi xuất hiện khi phân tích (1), lập kế hoạch (1), đánh giá (4) và viết cảnh (2). Lượt cuối trả 503 lúc 14:41:29. Có lỗi ở cả hai lần đánh giá liên tiếp của cùng một ca. Không có bằng chứng đã hết quota. Dữ liệu này chưa xác định nguyên nhân hạ tầng hay model. HTTP 200 cũng chưa xác nhận chất lượng nội dung.

Tại 14:50:26, billing tắt. Đã dùng 108/500 lượt miễn phí, còn 392 lượt so với mức cần dự phòng 96 lượt. Hạn mức đọc được là 15 lượt và 250.000 token đầu vào mỗi phút. Quota dùng chung có thể thay đổi, số liệu Monitoring có độ trễ.

Đến 15:47:23, billing vẫn tắt. Cửa sổ mới từ 15:00 chưa ghi nhận lượt dùng, ước còn 500/500 lượt miễn phí. Số còn lại được ước tính từ hạn mức trừ lượng dùng quan sát được, không phải hạn mức đã giữ chỗ. Truy vấn liên tục từ 14:00 đến 15:02:01 xác nhận vẫn có 53 lượt, trong đó 10 lỗi 503. Không xem khoảng trống số liệu là bằng chứng dịch vụ đã ổn định.

## Kiểm tra ngoại tuyến

Đã khóa lại bộ QA theo SHA squash, kiểm 6/6 brief, 16 prompt và cấu hình workflow trên SQLite tạm, chặn kết nối mạng. Sáu kiểm thử chính sách đạt. Kiểm nguồn nhận 6 hồ sơ hợp lệ và loại 55 biến thể sai. Không cấp quyền chạy thật và không sử dụng lại dự án cũ. Xem thêm [báo cáo hồi quy](readiness-31d7c038.md).

## Điều kiện mở lại

Theo [kế hoạch G0](next-p0.md#g0-replay), cần kiểm lại tín hiệu sử dụng mới trên đúng model, quota miễn phí còn ít nhất 96 lượt, billing tắt, đúng phiên bản, cấu hình và đích trace. Báo người phụ trách trước khi chạy. Nếu được duyệt, dùng sáu dự án mới, 16 lượt mỗi ca, tối đa 96 lượt gồm retry, timeout 180 giây. Dừng khi cùng mã 503 hoặc 429 xuất hiện lần thứ hai trong lô, mất trace, SHA đổi, thiếu quota hoặc có nguy cơ gửi trùng. Không dùng điểm của hai lô cũ để bổ sung.
