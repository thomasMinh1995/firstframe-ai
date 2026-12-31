# Thăm dò Gemini trước khi nghiệm thu lại #353

Ngày 30/12/2026, giờ Việt Nam. **Chưa chạy #353.** Không gọi ứng dụng staging, không dùng brief hoặc kịch bản thật và không thay đổi billing. Kết quả là tín hiệu thăm dò, không chấm điểm bộ ca gia đình.

## Phép thử

Dùng [gemini_probe.py](https://github.com/thomasMinh1995/firstframe-ai/blob/af167c688114e2441702bf61f2a6d07a7cdf2957/backend/scripts/gemini_probe.py) tại SHA `af167c68`. Hai yêu cầu trực tiếp đến Gemini Developer `gemini-3.5-flash-lite` có cùng nội dung và schema. Timeout 180 giây, tối đa 1.024 token đầu ra mỗi lượt, không retry. Dừng sau tối đa hai lượt. Kiểm billing trước và sau mỗi lần gửi. Đã chạy 9 kiểm thử công cụ và fixture ngoại tuyến trước khi gửi.

Mẫu yêu cầu kết thúc ngay khi con đặt bút xuống. Để đạt, phải đúng model, đúng cấu trúc, cảnh 1, nêu lỗi và dẫn nguyên văn “Mẹ mở cửa.” theo yêu cầu. Bộ kiểm đối chiếu dẫn chứng với câu nguồn và điều kiện dừng.

| Giờ gửi | HTTP | Thời gian POST | Token vào / ra | Cấu trúc và cảnh | Dẫn chứng |
|---|---|---|---|---|---|
| 16:14:58 | 200 | 0,855 giây | 52 / 68 | Đạt | Đạt |
| 16:23:30 | 200 | 3,473 giây | 52 / 74 | Đạt | Không khớp hành động, không qua grounded_problem |

Tổng 246 token, hai lượt cách nhau 8 phút 32 giây. Không lưu văn bản phản hồi thô hoặc khóa. Chỉ có thể xác nhận kết quả kiểm dẫn chứng, không suy đoán chính xác model đã viết gì. [Đợt thăm dò trước](readiness-4abdf1d2.md) cũng có hai phản hồi HTTP 200 và một lượt đạt dẫn chứng. Hai mẫu ngắn chưa chứng minh mức ổn định của chuỗi yêu cầu dài. Đây cũng không phải phép thử tích hợp chính sách hành động mới hoặc Critic của #919.

## Điều kiện chạy

**Đề xuất tạm hoãn #353.** Hai lượt trực tiếp không gặp 429 hay 503. Có thêm lỗi 503 trong cùng dự án và phiên bản staging đang thay đổi. Không có căn cứ suy ra model đã ổn định hoặc nguyên nhân lỗi chỉ do model. Dẫn chứng không đạt là vấn đề chất lượng cần theo dõi riêng, không phải lỗi dịch vụ.

- Cloud Monitoring đến 16:25:13 ghi nhận 4 lượt quota miễn phí của model từ đầu kỳ lúc 15:00. Có 3 HTTP 200 và 1 HTTP 503 trong số liệu GenerateContent toàn dự án. Hai biên nhận thăm dò đều trả 200 và nằm trong hai khoảng thời gian phù hợp. Do đó số liệu dự án có thêm một 200 và một 503 ngoài phép thử. Không xác định nguồn gọi chỉ từ chỉ số tổng hợp. Khoảng thống kê chứa lỗi 503 kết thúc lúc 16:24:31.
- Billing tắt. Còn ước tính 496/500 lượt, đủ dự phòng 96 lượt. Hạn mức 15 yêu cầu và 250.000 token đầu vào mỗi phút. Quota dùng chung, số liệu có thể trễ. Không suy ra số dư được giữ riêng cho #353.
- [Bản đã xác minh trước thăm dò](readiness-af167c68.md) chạy af167c68. Lúc 16:23:56, GitHub khởi động [triển khai tự động](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52720594613) cho [Import #920](https://github.com/thomasMinh1995/firstframe-ai/pull/920) tại 45c5ccb7. Lúc đối chiếu, job còn chạy. Không khởi chạy hoặc chạy lại job trong đợt thăm dò này. Phần thay đổi chỉ thuộc frontend và tài liệu. Mã ứng dụng backend, prompt và công cụ thăm dò không đổi.
- Bộ kiểm ngoại tuyến trên cả hai SHA đạt 6/6 đầu vào, 16 prompt khớp, 6 kiểm thử chính sách đạt. Nhận đúng 6 hồ sơ nguồn hợp lệ, loại 55 biến thể sai. Không dùng các kết quả này để tính điểm nghiệm thu.

Trước khi mở lô, kiểm tra deployment đã kết thúc, SHA đang phục vụ, cấu hình, trace và lịch sử dụng chung. Xem tín hiệu mới sau lỗi 503 qua Monitoring và log. Không tự thăm dò thêm. Xác minh lại billing và dự phòng quota rồi báo người phụ trách trước khi chạy. Nếu được duyệt, dùng sáu dự án mới, tối đa 16 lượt mỗi ca và 96 lượt cả lô gồm retry. Dừng khi cùng mã 503 hoặc 429 lặp lần hai trong lô, mất trace, đổi SHA, thiếu quota hoặc có nguy cơ gửi trùng. Không tính các lượt thăm dò vào lô.
