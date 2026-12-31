# Điều kiện nghiệm thu #353 sau #913 và #914

Ngày 30/12/2026, giờ Việt Nam. Chưa chạy lô staging #353. Đã sử dụng đủ hai lượt thăm dò được duyệt. Không tự gửi lại.

## Triển khai và QA ngoại tuyến

| PR | SHA trên dev | Bằng chứng |
| --- | --- | --- |
| [#913](https://github.com/thomasMinh1995/firstframe-ai/pull/913) | `bcf7de1e` | [CI](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52693112623) và [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52693112730) đạt. [Deployment](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52693112642) ghi thành công lúc 13:26:34. |
| [#914](https://github.com/thomasMinh1995/firstframe-ai/pull/914) | `4abdf1d2` | [CI](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52696385539) và [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52696385448) đạt. [Deployment](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52696385456/job/163085908416) ghi thành công lúc 13:51:51. |

Cả hai log ghi `install_rc=0`, `rollback=none` và `probe=200/200/401`. Bản #914 thay #913 và khớp dev tại lần kiểm. Không mở phiên QA trên VM.

Đã dùng hai checkout sạch và SQLite tạm, chặn mạng trong kiểm thử ngoại tuyến. Mỗi SHA đạt 446/446 kiểm thử backend liên quan, 6/6 nhóm kiểm chính sách QA, nhận 6/6 hồ sơ nguồn hợp lệ và chặn 55/55 biến thể sai. Sáu brief khớp checksum, 16 prompt khớp, cấu hình workflow và digest mã backend được kiểm giống nhau giữa hai bản. Không tạo dự án nghiệm thu, không sinh kịch bản, không tính điểm sáu ca.

## Gemini Developer

Dùng [phép thử có sẵn](../../../backend/scripts/gemini_probe.py) trên checkout `4abdf1d2`. Hai yêu cầu trực tiếp đến `gemini-3.5-flash-lite` bằng cùng tình huống bút và cửa hư cấu. Chỉ gửi ví dụ cố định, không gửi nội dung tác giả hoặc bộ ca QA. Không lưu khóa hay phản hồi thô. Không dùng lại kết quả cho điểm nghiệm thu.

| Gửi | HTTP | Thời gian POST | Token vào / ra | Schema và cảnh 1 | Dẫn chứng theo grounded_problem |
| --- | --- | ---: | ---: | --- | --- |
| 13:48:35 | 200 | 8,375 giây | 52 / 56 | Đạt | Đạt, khớp “Mẹ mở cửa.” |
| 13:51:56 | 200 | 39,893 giây | 52 / 72 | Đạt | Không đạt, trích dẫn không khớp hành động thừa theo bộ kiểm |

Tổng 232 token, không retry. Hai phản hồi cho thấy API có thể phục vụ yêu cầu mẫu. Chưa đủ dữ liệu để kết luận độ ổn định của toàn bộ workflow. Đường truyền khi kiểm tra GitHub và billing cũng bị gián đoạn nên chưa quy độ trễ cho riêng model. Ghi nhận riêng lỗi dẫn chứng, không tính là HTTP 503.

Cloud Monitoring lúc 13:54:41 ghi 55/500 lượt trong kỳ hiện tại, 51 HTTP 200 và 4 HTTP 503. So với 13:47:26, tăng đúng hai lượt HTTP 200, không thêm 503 hoặc 429. Còn 445 lượt miễn phí. Billing tắt trước và sau phép thử. Hạn mức quan sát của model là 15 yêu cầu/phút và 250.000 token đầu vào/phút.

## Điều kiện trước lô mới

Chờ xác nhận trước khi chạy. Kiểm lại SHA đang phục vụ, cấu hình, trace, billing và quota ngay trước khi gửi. Nếu SHA đổi, xác minh lại bản mới. Giữ [tiêu chí đã thống nhất](readiness-3570930c.md), 6 ca mới liên tiếp, tối đa 16 lượt/ca và 96 lượt/lô gồm retry. Không nối hoặc gộp lô cũ. Đối chiếu riêng dẫn chứng, nguồn và PDF. Dừng khi lặp cùng lỗi dịch vụ, thiếu bằng chứng, kết quả chưa rõ, sai cấu hình, thiếu quota hoặc có nguy cơ gửi trùng.
