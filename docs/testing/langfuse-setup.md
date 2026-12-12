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

## Kết quả ngày 12/12/2026

- Tạo khóa Developer cho project staging để vừa gửi vừa đọc trace. Lưu hai giá trị trong GitHub → Settings → Environments → staging → Environment secrets. Nhánh được phép là `dev`. Khóa không tự hết hạn, cần thu hồi khi thay hoặc ngừng sử dụng.
- Máy QA chạy SDK 5.3.0 qua HTTPS lúc 15 giờ 32 phút giờ Việt Nam. Kiểm project trước khi gửi và đối chiếu cả Observations API lẫn giao diện Tracing. Bản ghi `firstframe-qa-338` có đầu vào `fixture=synthetic`, đầu ra `ok=true`. ID khớp, đủ hai nhãn và đúng môi trường. Lưu ID đầy đủ và ảnh trong hồ sơ QA riêng.
- Trước và sau phép thử, bảng `events_full` local có 1.898 sự kiện, 105 ID trace riêng biệt. Dấu kiểm `groupBitXor(cityHash64(trace_id))` không đổi. Phép so sánh này kiểm số lượng và ID, không đọc nội dung người dùng.
- Kết quả chỉ xác nhận đường truyền từ máy QA đến Cloud. Image backend, lọc dữ liệu gửi đi và kiểm từ Compose thuộc #339.
