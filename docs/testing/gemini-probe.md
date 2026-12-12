# Kiểm khả dụng Gemini cho staging (#346)

## Kết quả ngày 12/12/2026

Đã nhập `firstframe-staging` vào AI Studio. Trên trang [Projects](https://aistudio.google.com/projects), project của VM đang dùng Cloud Free Trial và báo **Prepayment required**. Google Cloud vẫn hiển thị nút Enable cho Gemini API sau khi nhập.

- [Rate limits](https://aistudio.google.com/rate-limit) của đúng project hiển thị Free level. Bật All models. Dòng [`gemini-3.5-flash-lite`](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) có 15 RPM, 250.000 TPM, 500 RPD. Tại thời điểm kiểm, cả ba số sử dụng đều bằng 0. Model hỗ trợ đầu ra cấu trúc. [Việt Nam](https://aistudio.google.com/docs/available-regions) nằm trong danh sách hỗ trợ.
- [Bảng giá](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) miễn phí đầu vào và đầu ra chuẩn trên Free tier. Quota hiển thị chưa xác nhận project đủ điều kiện. [Google Cloud Free Trial](https://aistudio.google.com/docs/billing#cloud-free-trial) của VM không chi trả cho Gemini. Không nạp tiền, kích hoạt trả phí hoặc gỡ liên kết billing của VM.
- Khi chưa rõ quyền dùng dữ liệu, áp dụng quy tắc cho [dịch vụ miễn phí](https://aistudio.google.com/docs/terms#unpaid-services). Google có thể dùng nội dung để cải thiện sản phẩm và có thể có người đọc. Chỉ gửi dữ liệu hư cấu đã duyệt.
- Đã dừng trước khi cấp khóa và gọi thật. Không có HTTP thực, model trả về, token, độ trễ hay kết quả schema. HTTP 402 dưới đây là kiểm thử giả lập. Có thể tách [project mới trong AI Studio không gắn billing](https://docs.cloud.google.com/billing/docs/how-to/modify-project) khi được duyệt. Kiểm lại hạn mức trên project đó.

## Điều kiện và cách chạy một yêu cầu

1. Xác minh quyền dùng project và Gemini API, kiểm [hạn mức thực tế](https://aistudio.google.com/rate-limit) cho đúng project và model. Ghi ID model, RPM, TPM, RPD, gói và khu vực khả dụng. Nếu thiếu quyền hoặc không có quota phù hợp, dừng tại đây.
2. Kiểm [giá và điều kiện dùng dữ liệu](https://ai.google.dev/gemini-api/docs/pricing) của model, [điều khoản](https://ai.google.dev/gemini-api/terms) và [nguồn thanh toán](https://aistudio.google.com/docs/billing#cloud-free-trial). Chỉ dùng tình huống bút và cửa hư cấu. Không gửi tài liệu riêng, dữ liệu người dùng hoặc đáp án A/B. Không dùng tín dụng thử VM để dự toán Gemini.
3. Chỉ khi đã xác nhận lượt gọi miễn phí, cấp `GEMINI_API_KEY` riêng ở runtime và đặt `GEMINI_MODEL` bằng ID đã kiểm. Từ `backend/` của checkout sạch với các dependency của repo, chạy đúng một lần

```sh
PYTHON_DOTENV_DISABLED=1 python -m scripts.gemini_probe --model "$GEMINI_MODEL" --confirm-free-quota
```

Cờ xác nhận là thao tác của người vận hành. Công cụ không tra cứu số dư hay thay đổi billing. Một lần chạy gửi tối đa một yêu cầu, giới hạn 1.024 token đầu ra và timeout HTTP 180 giây. Nếu nhận 402, dừng và kiểm lại điều kiện thanh toán của project. Với 429, kiểm hạn mức và thời điểm làm mới. Không tự gửi lại sau lỗi, hết thời gian hoặc khi chưa rõ kết quả.

4. Ghi model yêu cầu và thực nhận, thời gian, số token, trạng thái HTTP và kết quả xác thực bằng `OutlineCutReview` gốc. Trường thiếu ghi chưa xác minh. Schema đạt chỉ xác nhận định dạng. Độ đúng của lỗi điểm dừng sẽ đo tại #349. Tắt quyền dùng khóa thử khi kết thúc và không mở rộng nếu chưa được cấp ngân sách.
