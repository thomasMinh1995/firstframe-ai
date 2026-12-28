# P0 05 · Nghiệm thu từ brief đến PDF ngày 28/12/2026

**Chưa đạt điều kiện phát hành.** Một phim đi hết luồng. Hai ca gián đoạn do dịch vụ, ba ca chưa gửi. Giữ #353 và #725 mở. Không thay kết quả bằng lượt khác.

## Phiên bản và phạm vi

- [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52316231233) ở [ff3da33e](https://github.com/thomasMinh1995/firstframe-ai/commit/ff3da33eda849622b26312c4fd644e7da3824253), sau #866, #852 và #867. Đã so SHA runtime, image, cấu hình, trạng thái healthy và mã ứng dụng trước và sau lô. Không chèn bản vá. Dùng TestClient trong container riêng của image staging, SQLite tạm, không đo độ trễ trình duyệt.
- Xác nhận cả 6 brief v1 bằng manifest và checksum, gồm 4 ca công khai và 2 ca kín. Đối chiếu v1.1 bằng bảng kiểm đã khóa trên cùng bản chụp. Chạy thử cả 6 ngoại tuyến, không gửi yêu cầu. Kiểm đủ 16 tệp prompt và đích Langfuse trước khi chạy thật.
- Gemini Developer `gemini-3.5-flash-lite`, 180 giây mỗi yêu cầu, tối đa 16 lượt mỗi ca gồm cả retry. Billing tắt. Chỉ chạy một lô, không chạy bù.
- **Khác với dự toán trong plan.** Mốc 96 là trần được phép. Ban đầu có 137 lượt miễn phí. Còn 57 theo bộ đếm dùng chung lúc mở lô. Đã giới hạn lô theo số còn lại, kiểm lại trước từng ca và chỉ cho phép tối đa một lần nối sau 429 hoặc 503 mỗi ca. Dừng khi nhà cung cấp báo hết hạn mức ngày. Bộ đếm tổng hợp có độ trễ, không dùng hiệu số của dự án để tính lượt QA.

## Kết quả thực tế

| Ca | Điểm dừng | HTTP 200 / 503 / 429 | Trace khớp | Token vào / ra | Tổng giây chờ provider |
|---|---|---:|---:|---:|---:|
| 01 | PDF bản 1, góp ý chưa hoàn tất | 9 / 1 / 0 | 10/10 | 22.681 / 3.592 | 39,0 |
| 02 | Lập kế hoạch, dịch vụ không sẵn sàng | 1 / 2 / 0 | 3/3 | 1.837 / 193 | 9,6 |
| 03 | Duyệt dàn cảnh, hết hạn mức ngày | 5 / 1 / 1 | 7/7 | 20.327 / 2.450 | 34,3 |
| 04–06 | Chưa gửi | 0 / 0 / 0 | Không áp dụng | Chưa đo | Chưa đo |

Tổng 20 lượt gửi, gồm 3 lượt thử lại sau 503. Có 15 phản hồi 200, 4 lỗi 503 và 1 lỗi 429. Khớp 20/20 với Langfuse theo bước, dấu vân tay prompt, input và schema. Kiểm nội dung, token hoặc mã lỗi tương ứng và đối chiếu riêng trace brief. Không có generation dư. 15 phản hồi có số liệu gồm 44.845 token vào và 6.235 token ra, tổng 51.080. Thời gian chờ provider cộng dồn 82,9 giây, trung vị phản hồi 200 là 3,533 giây. Chưa có chứng từ chi phí bằng tiền.

| Tiêu chí trên bản cuối | Đã xác minh | Phần còn thiếu |
|---|---:|---:|
| Liền mạch v1 | 1/6 | 5 chưa xác minh |
| Liền mạch v1.1 | 1/6 | 5 chưa xác minh |
| Mốc v1 | 9/58 | 49 chưa xác minh |
| Điểm dừng | 2/13 | 11 chưa xác minh |
| PDF khớp phiên bản và thứ tự khối | 1/6 | 5 chưa có PDF |
| Ước tính 120–180 giây | 1/6 | 5 chưa đo |

- Ca 01 đạt 9/9 mốc v1 ở từng bước từ Story Plan tới PDF. V1.1 đạt 9 mốc cùng 2 kiểm tra phạm vi ở mỗi bước. PDF 2 trang, 18/18 khối khớp đúng thứ tự và nội dung đã chọn. Bốn câu thoại không trùng. Hai cảnh ước tính 54 và 87 giây theo `performed_seconds` và 190 tiếng thoại/phút. Tổng 141 giây, chưa bấm giờ diễn. API báo `review_error_code=incomplete` dù bản thảo đã ở trạng thái ready. Cần kiểm luồng góp ý riêng.
- Ca 02 chỉ có brief. Ca 03 có Story Plan đạt 9/9 mốc v1, 11/11 mục v1.1. Bản dàn cảnh đầu bị chặn, bản tiếp theo chưa duyệt xong khi `outline_cut_review` nhận 429. Không tính bản thô hay điểm Story Plan vào số mốc ở PDF.
- Không kết luận chất lượng trên ca chưa sinh xong hoặc ca kín. Không mở rộng phát hành từ kết quả này. Các bản chụp, PDF, phiếu chấm, ID trace và gói đối soát nằm ngoài Git.

## Việc còn lại

Kiểm nguyên nhân góp ý chưa hoàn tất của ca 01 từ bằng chứng đã lưu. Theo dõi 503 riêng với lỗi nội dung. Trước một đợt khác cần phân bổ hạn mức miễn phí để tránh cạnh tranh từ tác vụ khác và cần quyền chạy mới. Không tự khởi động lại lô này.
