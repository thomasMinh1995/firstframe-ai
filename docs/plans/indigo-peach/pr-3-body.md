## Tự phục vụ phông tiếng Việt cho landing và đăng nhập

Closes #416

`fix/indigo-public-type` → `dev` · Độc lập. Đưa Be Vietnam Pro và Source Serif 4 của phương án B vào các màn công khai theo CSS hiện có, hỗ trợ dấu và chữ nghiêng. Giữ kiểu chữ riêng của kịch bản.

Phông được phục vụ cùng ứng dụng, không phụ thuộc CDN. Kiểm font thực, bàn phím, đăng nhập giả lập, trích đoạn đọc được và không tràn.

- Baseline ___ · `node tests/authentication.browser.cjs · checkPublicTypography`. RED ___, GREEN ___.
- Checkout và dữ liệu cách ly ___. Chrome 320/390/768/1440, bàn phím, focus và tương phản ___.
- Cổng frontend và suite liên quan ___. Diff check ___, tổng dòng thêm + xóa ___/499.
- Chờ xác nhận riêng trước khi squash.
