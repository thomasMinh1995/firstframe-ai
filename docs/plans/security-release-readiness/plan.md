# SEC-02 · Chuẩn bị phát hành xác thực

- Issue [#247](https://github.com/thomasMinh1995/firstframe-ai/issues/247).
- Nhánh `docs/security-release-readiness`, PR vào `dev`, baseline `11c1ce83cb61324af23063119dd5a6c5fd9105a5`.
- Dự toán 70–120 dòng thêm và xóa.

## Phạm vi và nghiệm thu

- Tài liệu staging nêu đúng cấu hình Google ở frontend và backend, HTTPS, CORS và quy trình gán chủ cho dự án SQLite cũ.
- Checklist xác nhận 401, 403 và 404 cùng luồng lưu và xuất PDF. Dùng dữ liệu giả để kiểm tra tự động.
- Thực hiện checklist Google thật trên staging khi có môi trường và tài khoản thử đã cấp. Dùng kết quả staging và SEC-01 để quyết định phát hành sang `main`.

## Kiểm chứng

- RED/GREEN không áp dụng cho PR tài liệu.
- Đối chiếu biến cấu hình, lệnh SQLite và checklist với mã hiện hành.
- Qua 19 ca trong `tests/test_authentication.py` với SQLite tạm và dotenv tắt. Mã backend giống nhau tại mốc chạy fixture và mốc PR.
- Qua chuỗi frontend, build và kiểm tra liên kết tài liệu. Tự review PR và theo dõi CI.
