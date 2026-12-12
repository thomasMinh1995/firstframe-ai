# Langfuse Cloud · Kiểm project staging (#338)

Ngày 12/12/2026 đã tạo project riêng `firstframe-staging` trên gói Hobby ở [Tokyo](https://langfuse.com/security/data-regions). Không cài thêm dịch vụ lên VM ứng dụng. Tắt tính năng AI tùy chọn gửi dữ liệu cho Bedrock. Giữ nguyên project local.

## Vận hành

- [Hobby](https://langfuse.com/pricing) có 50.000 đơn vị mỗi tháng, tối đa hai người dùng. Dừng chạy hàng loạt khi gần hết hạn mức. Không nâng gói tự động.
- Chỉ cấp quyền cho người vận hành và QA cần truy cập. [30 ngày truy cập](https://langfuse.com/faq/all/data-access-vs-data-retention) không phải thời hạn tự xóa. Chỉ dùng dữ liệu hư cấu cho phép thử này. Xóa trace thử khi kết thúc thời gian đối chiếu.
- Trong Project Settings → API Keys, dùng khóa riêng của project staging. Cấp cặp khóa cho tiến trình QA qua biến môi trường an toàn. Không dùng khóa local, nhập khóa vào lệnh, đưa vào image hoặc chụp màn hình khóa.
- Khi đổi khóa, thử khóa mới rồi thu hồi khóa cũ trong cùng trang. Khi có sự cố, vô hiệu hóa khóa bị lộ ngay và tắt xuất trace cho tới khi xác minh lại.

## Gửi và đọc lại

Trong checkout sạch, tạo môi trường Python riêng và cài `backend/requirements-langfuse.txt`. Kiểm `LANGFUSE_PUBLIC_KEY` và `LANGFUSE_SECRET_KEY` đã được cấp riêng. Từ `backend/` chạy

```sh
PYTHON_DOTENV_DISABLED=1 LANGFUSE_BASE_URL=https://jp.cloud.langfuse.com python -m scripts.langfuse_setup
```

Công cụ xác nhận project trước khi gửi một span hư cấu. Đọc lại qua Observations API theo ID, môi trường `staging` và hai nhãn `benchmark`, `qa-338`. Dùng `benchmark` cho lượt đo, bỏ nhãn này ở lượt thường. Nếu chưa thấy bản ghi, tra cứu ID trên giao diện trước khi chạy lại.

Đối chiếu số trace local và dấu kiểm tập ID trước và sau, không xuất nội dung. Mốc trước thử trên máy QA là 105 trace và 1.898 sự kiện. Ghi ID, nhãn, giờ kiểm và kết quả đối chiếu trong hồ sơ QA riêng. Chỉ xác nhận kết nối Cloud sau khi đọc lại được ID. Việc cấp cấu hình cho container thuộc #339.
