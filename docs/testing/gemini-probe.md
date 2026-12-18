# Kiểm khả dụng Gemini cho staging (#346)

## Kết quả ngày 12/12/2026

Đã tạo project riêng `firstframe-gemini-staging` trong [AI Studio](https://aistudio.google.com/projects). Google cấp ID `gen-lang-client-0978149037`. Google Cloud ghi nhận Gemini API đã bật. `gcloud billing projects describe gen-lang-client-0978149037 --format='value(billingEnabled)'` trả `False`. Giữ nguyên [trạng thái không gắn billing](https://docs.cloud.google.com/billing/docs/how-to/modify-project). Project VM `firstframe-staging` từng báo **Prepayment required** nên đã dừng ở đó trước khi tạo khóa hoặc gọi model.

- [Rate limits](https://aistudio.google.com/rate-limit) của project mới hiển thị Free level. Bật All models. Dòng [`gemini-3.5-flash-lite`](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) có 15 RPM, 250.000 TPM, 500 RPD. Ngay trước phép thử, cả ba số sử dụng đều bằng 0. Model hỗ trợ đầu ra cấu trúc. [Việt Nam](https://aistudio.google.com/docs/available-regions) nằm trong danh sách hỗ trợ.
- [Bảng giá](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) miễn phí đầu vào và đầu ra chuẩn trên Free tier. Quota hiển thị chưa xác nhận project đủ điều kiện. [Google Cloud Free Trial](https://aistudio.google.com/docs/billing#cloud-free-trial) của VM không chi trả cho Gemini. Không nạp tiền, kích hoạt trả phí hoặc gỡ liên kết billing của VM.
- Khi chưa rõ quyền dùng dữ liệu, áp dụng quy tắc cho [dịch vụ miễn phí](https://aistudio.google.com/docs/terms#unpaid-services). Google có thể dùng nội dung để cải thiện sản phẩm và có thể có người đọc. Chỉ gửi dữ liệu hư cấu đã duyệt.
- Khóa riêng của project được chuyển qua bộ nhớ vào GitHub Environment `staging` cho nhánh dev. Không đặt vào Git, frontend hay image. VM vẫn tắt AI. Cấu hình runtime thuộc #348.

### Một yêu cầu hư cấu được duyệt

Lúc 16 giờ 20 phút giờ Việt Nam, gọi đúng một lần hàm `probe` của commit `64dd7d3a2965709aa04f4ee2f053d6303870884f` với bộ đo bao ngoài lệnh POST. Ghi các trường dưới đây từ cùng phản hồi. Không lưu khóa hoặc phản hồi thô.

| Phép kiểm | Kết quả |
| --- | --- |
| Yêu cầu và model trả về | `gemini-3.5-flash-lite` |
| HTTP và thời gian | 200, 1.296 ms cho POST và 1.298 ms gồm xác thực schema |
| Token | 52 đầu vào, 59 đầu ra, tổng 111 |
| Schema, cảnh và hành động | `OutlineCutReview` hợp lệ, cảnh 1. Hành động thừa “Mẹ mở cửa.” |
| Dẫn chứng | `grounded_problem` chấp nhận khi dùng câu “Dừng khi con đặt bút xuống.” và dàn cảnh “Con đặt bút xuống. Mẹ mở cửa.” |
| Chi phí và giới hạn | Free tier, không gắn billing, không bật trả phí, không gửi lại. Ngân sách thử 1/1 đã dùng hết. |

Kết quả cho phép tiếp tục #347. Chưa phải phép đo A/B hay một lượt workflow staging. Chỉ thực hiện thêm yêu cầu thật khi có ngân sách và phạm vi được duyệt.

## Điều kiện và cách chạy một yêu cầu

Công cụ này chỉ kiểm Gemini Developer API. Nếu biến `GEMINI_BACKEND` trong shell có giá trị khác `developer`, kể cả chuỗi rỗng, công cụ dừng trước khi gửi. Khi không đặt biến này, công cụ giữ mặc định Developer. Không dùng phép thử này để xác nhận Vertex AI.

1. Xác minh quyền dùng project và Gemini API, kiểm [hạn mức thực tế](https://aistudio.google.com/rate-limit) cho đúng project và model. Ghi ID model, RPM, TPM, RPD, gói và khu vực khả dụng. Nếu thiếu quyền hoặc không có quota phù hợp, dừng tại đây.
2. Kiểm [giá và điều kiện dùng dữ liệu](https://ai.google.dev/gemini-api/docs/pricing) của model, [điều khoản](https://ai.google.dev/gemini-api/terms) và [nguồn thanh toán](https://aistudio.google.com/docs/billing#cloud-free-trial). Chỉ dùng tình huống bút và cửa hư cấu. Không gửi tài liệu riêng, dữ liệu người dùng hoặc đáp án A/B. Không dùng tín dụng thử VM để dự toán Gemini.
3. Chỉ khi đã xác nhận lượt gọi miễn phí, cấp `GEMINI_API_KEY` riêng ở runtime và đặt `GEMINI_MODEL` bằng ID đã kiểm. Từ `backend/` của checkout sạch với các dependency của repo, chạy đúng một lần

```sh
PYTHON_DOTENV_DISABLED=1 python -m scripts.gemini_probe --model "$GEMINI_MODEL" --confirm-free-quota
```

Cờ xác nhận là thao tác của người vận hành. Công cụ không tra cứu số dư hay thay đổi billing. Một lần chạy gửi tối đa một yêu cầu, giới hạn 1.024 token đầu ra và timeout HTTP 180 giây. Nếu nhận 402, dừng và kiểm lại điều kiện thanh toán của project. Với 429, kiểm hạn mức và thời điểm làm mới. Không tự gửi lại sau lỗi, hết thời gian hoặc khi chưa rõ kết quả.

4. Ghi model yêu cầu và thực nhận, thời gian, số token, trạng thái HTTP và kết quả xác thực bằng `OutlineCutReview` gốc. Trường thiếu ghi chưa xác minh. Schema đạt chỉ xác nhận định dạng. Độ đúng của lỗi điểm dừng sẽ đo tại #349. Kết thúc tiến trình thử để giải phóng khóa trong bộ nhớ. Giữ secret của staging tách khỏi runtime cho đến #348. Thu hồi khóa trong AI Studio khi ngừng sử dụng.
