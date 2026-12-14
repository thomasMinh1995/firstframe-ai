## Áp dụng Indigo & Peach cho nền, điều khiển và điều hướng FirstFrame

Closes #414

`fix/indigo-workspace-foundation` → `dev` · Độc lập. Đặt biến CSS theo vai trò, tăng sắc chàm cho khung Workspace và đăng nhập Google, giữ mặt giấy sáng. Tách viền trường khỏi đường ngăn và sửa nhãn thư viện 4,43:1. Cập nhật DESIGN.md và kế hoạch theo phương án B.

Dùng màu B, kiểm tương phản chữ, viền và focus, đủ trạng thái nhập/lưu/lỗi, giữ hợp đồng bàn phím và các luồng Workspace.

- Baseline ___ · `node tests/indigo-foundation.cjs`. RED ___, GREEN ___.
- Checkout và dữ liệu cách ly ___. Chrome 320/390/768/1440, bàn phím, focus và tương phản ___.
- Cổng frontend và suite liên quan ___. Diff check ___, tổng dòng thêm + xóa ___/499.
- Chờ xác nhận riêng trước khi squash.
