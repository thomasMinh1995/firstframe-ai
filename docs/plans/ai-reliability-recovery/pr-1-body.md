# PR 1 · Nhận diện lần từ chối có thể thử lại

Refs #353

Nhánh `fix/gemini-draft-retry-window` vào dev · Đầu chuỗi · dự toán 240/499 dòng. SHA tham chiếu `cdb033107b21cbccf2e0ec253fc9964b39dc8d5d`. Cập nhật SHA nền thực tế trước khi chạy.

## Phạm vi

backend/app/infrastructure/gemini_provider.py, application/ai_provider.py và draft_workflow.py.

Giữ _confirmed_rejection. Tại chỗ ghi rejection vào calls, chỉ gắn mốc retry_not_before cho Gemini Developer API trả 503 rõ ràng trước khi có dữ liệu. Dùng giờ UTC nhận lỗi + 65 giây. Nếu có Retry-After, lấy mốc muộn hơn từ số giây hoặc HTTP-date. Nếu header hỏng hoặc yêu cầu chờ trên 90 giây thì bỏ tự động. Không lưu header thô, không đổi logic 429, không thêm vòng gửi.

## Kiểm thử và nghiệm thu

HTTP 503 hợp lệ chưa có mốc → kiểm đồng hồ giả tại 65 giây, header 80 giây, ngày HTTP, quá dài, âm và hỏng. Kiểm thân lỗi mâu thuẫn, dữ liệu sinh kèm lỗi, timeout, 429, stream dở và provider khác không có mốc. Mỗi ca đúng một lần gửi.

```sh
(cd backend && PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_gemini_provider.py tests/test_draft_unavailable.py tests/test_gemini_stream.py)
```

Áp dụng [ma trận, kiểm chung và cách khôi phục](plan.md). Trước khi mở PR ghi SHA, kết quả trước/sau, số dòng thực tế và bằng chứng đã lọc. Giữ cờ mặc định tắt. Chưa chạy.
