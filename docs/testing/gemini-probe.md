# Kiểm khả dụng Gemini cho staging (#346)

Ngày 12/12/2026, project `firstframe-staging` có trong danh sách có thể nhập của AI Studio. Trang Gemini API hiển thị Enable và kiểm danh sách dịch vụ đang bật cho kết quả 0 với Generative Language API. Việc project Compute Engine đang dùng thử chưa xác nhận được quota model.

1. Xác minh quyền dùng project và Gemini API, kiểm [hạn mức thực tế](https://aistudio.google.com/rate-limit) cho đúng project và model. Ghi ID model, RPM, TPM, RPD, gói và khu vực khả dụng. Nếu thiếu quyền hoặc không có quota phù hợp, dừng tại đây.
2. Kiểm [giá và điều kiện dùng dữ liệu](https://ai.google.dev/gemini-api/docs/pricing) của model, [điều khoản](https://ai.google.dev/gemini-api/terms) và [nguồn thanh toán](https://aistudio.google.com/docs/billing#cloud-free-trial). Chỉ dùng tình huống bút và cửa hư cấu. Không gửi tài liệu riêng, dữ liệu người dùng hoặc đáp án A/B. Không dùng tín dụng thử VM để dự toán Gemini.
3. Chỉ khi đã xác nhận lượt gọi miễn phí, cấp `GEMINI_API_KEY` riêng ở runtime và đặt `GEMINI_MODEL` bằng ID đã kiểm. Từ `backend/` của checkout sạch với các dependency của repo, chạy đúng một lần

```sh
PYTHON_DOTENV_DISABLED=1 python -m scripts.gemini_probe --model "$GEMINI_MODEL" --confirm-free-quota
```

Cờ xác nhận là thao tác của người vận hành. Công cụ không tra cứu số dư hay thay đổi billing. Một lần chạy gửi tối đa một yêu cầu, giới hạn 1.024 token đầu ra và timeout HTTP 180 giây. Không tự gửi lại khi gặp 429, hết thời gian hoặc chưa rõ kết quả.

4. Ghi model yêu cầu và thực nhận, thời gian, số token, trạng thái HTTP và kết quả xác thực bằng `OutlineCutReview` gốc. Trường thiếu ghi chưa xác minh. Schema đạt chỉ xác nhận định dạng. Độ đúng của lỗi điểm dừng sẽ đo tại #349. Tắt quyền dùng khóa thử khi kết thúc và không mở rộng nếu chưa được cấp ngân sách.
