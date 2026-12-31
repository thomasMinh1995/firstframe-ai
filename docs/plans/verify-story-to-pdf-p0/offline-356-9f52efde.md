# #356 và độ ổn định Gemini trước #353 · 29/12/2026

**Chưa đề nghị chạy lại #353.** Lượt xử lý này chỉ phát lại phản hồi đã lưu và đọc số liệu dịch vụ. Không gửi brief, không chạy staging và không thay đổi billing.

## Nhận xét về điểm cắt

[PR #890](https://github.com/thomasMinh1995/firstframe-ai/pull/890) có 77 dòng thay đổi, đã tự review và đối chiếu diff với bản kiểm thử. [CI đạt 4/4](https://github.com/thomasMinh1995/firstframe-ai/pull/890/checks) trên `1a2bf755`. Chưa merge hay triển khai.

Ở [ca 01 trên `9f52efde`](staging-9f52efde.md), bản kế hoạch đã giữ vị trí đạo cụ từ đầu và kết bằng đúng câu hỏi. Critic cho rằng thẻ cuối phải nhắc lại lệnh cắt và trạng thái đã có. Luồng cũ bỏ đề xuất viết thêm nhưng vẫn hiển thị nhận xét vì `uncertain` trả về trước bước kiểm căn cứ. Mẫu nhận dạng trước đó cũng bỏ sót cách nói “chưa thể hiện rõ việc cắt”.

Ứng viên `1a2bf75540b89b6a5a67966ebfc9b8a086f243b5` kiểm nhận xét này ngay cả khi Critic chưa chắc chắn. Chỉ áp dụng khi toàn đoạn kết có sẵn và kết đúng câu khóa. Giữ câu hỏi về chi tiết khác, trường hợp đã viết thêm sau câu khóa và nhận xét về câu hỏi trước. Hướng dẫn Gemini tiếng Việt và tiếng Anh yêu cầu xem ai nói và trạng thái ở các thẻ trước. Không gán lại nhãn, thay bản thảo hay thêm lượt gọi.

| Kiểm tra ngoại tuyến | Kết quả |
|---|---|
| Cùng bộ kiểm tra trọng tâm | Nền 7 trượt và 21 đạt. Ứng viên 28/28 đạt. |
| Phát lại ca 01 qua lớp Critic | Trên nền khớp dấu băm đầu vào, prompt và schema, công bố một nhận xét `uncertain`. Ứng viên giữ đầu vào, schema và dữ liệu nguồn, đổi prompt. Nhận xét bị từ chối với `invalid_decision`. Mỗi lượt dùng một phản hồi giả lập. |
| Phát lại 5 phản hồi ở [lô trước](staging-af183b6b.md) | Giữ kết quả trên nền. Chặn 01 và 03 do thiếu căn cứ, 02 và 04 do mã nội bộ. 05 được công bố. |
| BK-07 | Hai lượt 7/7 nhãn và nội dung. Nhóm mở rộng 4/4 nội dung, 3/4 nhãn. `gate-question` cũ vẫn trả `uncertain` thay vì `aligned`. |
| Kiểm thử cục bộ | Backend 11.281 đạt, 1 bỏ qua, 7 cảnh báo Pydantic. Frontend qua typecheck, lint, 57 bộ kiểm thử và build. Trình duyệt mobile đạt 62/62 với dữ liệu QA. |

Khi kiểm lại trên đầu ra mới cần chấm riêng chất lượng và khả năng tạo góp ý hợp lệ. Chặn một nhận xét sai có thể khiến tác giả chưa nhận được góp ý. Kết quả phát lại chưa chứng minh Gemini sẽ trả về nhận xét đúng. Giữ mở #356.

## Số liệu dịch vụ

| Nguồn | Lượt gửi | HTTP 200 | HTTP 503 | Bước gặp 503 |
|---|---:|---:|---:|---|
| Lô `af183b6b` | 39 | 37 | 2 | Góp ý kịch bản và Critic Story Plan |
| Lô `9f52efde` | 5 | 3 | 2 | Lập Story Plan và tạo dàn cảnh |
| Dự án dùng chung từ 15:00 tới 16:23 giờ Việt Nam, bao gồm cả hai lô | 53 | 49 | 4 | Cloud Monitoring |

Bốn lỗi 503 trả về trong 1,395–2,911 giây, trước ngưỡng chờ 180 giây. Không thấy 429 trong cửa sổ trên. Lúc 16:13, billing tắt, còn 447/500 lượt miễn phí. Các lỗi đến từ bốn bước khác nhau, chưa đủ căn cứ đổi prompt, model hoặc tăng số lần thử lại để xử lý lỗi dịch vụ.

Số liệu dự án dùng chung bao gồm 9 lượt thành công ngoài hai lô. Nhật ký từng lô xác định bước thất bại, Cloud Monitoring xác nhận tổng số phản hồi theo HTTP. Lô thứ hai dừng sớm nên tỷ lệ lỗi của nó không đại diện cho mọi yêu cầu. Chưa đủ dữ liệu quy lỗi cho bản sửa hoặc kết luận Gemini đã phục hồi. Kiểm tra này chỉ dùng Cloud Monitoring và log hiện có, không thăm dò trực tiếp bằng cách sinh nội dung.

Đọc lại đến 16:23:35 cho cùng tổng số và cùng hạn mức, billing vẫn tắt. Cửa sổ cuối có lượt dùng kết thúc lúc 16:08:52. Khoảng gần 15 phút tiếp theo chưa ghi nhận mẫu thành công mới. Hệ thống giám sát có thể có độ trễ.

## Trước khi nghiệm thu lại

Giữ riêng lô đã dừng. Sau khi có dữ liệu sử dụng thực tế mới, đối chiếu phản hồi thành công và lỗi trên cùng model. Khi bản sửa đã tích hợp, khóa lại SHA và cấu hình Critic mới, kiểm 6 đầu vào ngoại tuyến, báo người giao việc trước khi chạy staging. Không dùng lại bộ chạy đã khóa theo prompt cũ.
