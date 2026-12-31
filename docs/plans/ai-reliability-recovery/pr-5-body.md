# PR 5 · Chứng minh phục hồi từ brief đến PDF

Refs #353

Nhánh `feat/draft-503-acceptance` vào dev · Sau PR 4 · dự toán 320/499 dòng. SHA tham chiếu `cdb033107b21cbccf2e0ec253fc9964b39dc8d5d`. Cập nhật SHA nền thực tế trước khi chạy.

## Phạm vi

backend/tests, frontend/tests và fixture browser hiện có, docs/testing.

Bổ sung chuỗi phản hồi giả xác định vào fixture, dùng đồng hồ giả hoặc thời hạn fixture để tránh đợi thật. Chạy ma trận trong plan. Ghi bảng đối soát calls, trace sẵn có, bản chọn, nội dung PDF, cách bật tắt và kết quả. Không thêm dashboard hay dịch vụ.

## Kiểm thử và nghiệm thu

Đầu tiên chạy ca 503 rồi 200 với cờ tắt để chứng minh cần bấm tay. Bật cờ trên cùng fixture phải nối đúng bước. Đây là PR kiểm chứng tích hợp, ghi kết quả thật nếu đã xanh, không ép tạo lỗi. Kiểm thêm hai tab, reload, hủy và tắt cờ giữa lúc chờ.

```sh
(cd backend && PYTHON_DOTENV_DISABLED=1 python -m pytest -q)
(cd frontend && pnpm test:browser:screenplay-mobile)
```

Áp dụng [ma trận, kiểm chung và cách khôi phục](plan.md). Trước khi mở PR ghi SHA, kết quả trước/sau, số dòng thực tế và bằng chứng đã lọc. Giữ cờ mặc định tắt. Chưa chạy.
