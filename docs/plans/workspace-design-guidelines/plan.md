# Task 11 · Mở rộng DESIGN.md cho Workspace

- Loại **docs**. Issue [#182](https://github.com/thomasMinh1995/firstframe-ai/issues/182).
- Nhánh `docs/workspace-design-guidelines` từ `dev` tại `ab704426f577fc3a9f87a1463b9c0e02c1eeb8b0`, sau khi task 1–10 đã merge.
- Một PR vào `dev`, dự toán 180–230 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Mục tiêu và nghiệm thu

1. Dùng bản DESIGN.md hiện có trong workspace làm điểm xuất phát. Đối chiếu hướng dẫn đọc và xuất PDF với giao diện hiện tại trước khi đưa tài liệu vào `dev`.
2. Bao phủ sáu bước, điều hướng mobile, tiến độ tạo nháp, quản lý dự án và tài khoản, Bản đã lưu và công cụ phụ. Ghi các nhãn hiện hành và quy tắc đặt tên cho thay đổi về sau.
3. Nêu đường quay lại nguồn, phạm vi bị ảnh hưởng, cấu trúc góp ý, phạm vi sửa, bước xem trước và xác nhận, nhận bản nháp và nhận diện phiên bản xuất.
4. Giữ các quy tắc màu, kiểu chữ và trạng thái đọc/xuất đã kiểm chứng. Thêm checklist cho 320 px, 390 px, desktop và bàn phím. Liên kết đối chiếu tới mã, các plan đã merge và suite browser.

## Trình tự kiểm chứng

1. Đối chiếu mục 1–10 với các plan đã merge và mã ở baseline.
2. Viết [DESIGN.md](../../../DESIGN.md), rà nhãn và luồng thao tác. Kiểm tra liên kết Markdown nội bộ và diff.
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend của checkout cách ly. RED/GREEN N/A vì PR tài liệu. Dùng kết quả browser ở 320 px và 390 px trên baseline để đối chiếu.
4. Xác nhận số dòng thay đổi và mở PR vào `dev`.
