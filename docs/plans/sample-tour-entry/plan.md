# Mở truyện mẫu từ Workspace và kiểm luồng dùng thử song ngữ

**Sau #998** · #980 đã đóng. Giữ [phiếu xác minh trước G8a](../muc-adaptive-guidance/plan.md#g8-t3-scroll) độc lập với kết quả CI. Liên kết Refs bên dưới thuộc kế hoạch T2 ban đầu.

**[#993](https://github.com/thomasMinh1995/firstframe-ai/pull/993) đã vào dev tại `880021eb`.** [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53111366174), [Mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53111366069) và [staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53111366100) đã đạt. Đối chiếu [ba hành trình trước G8a](../muc-adaptive-guidance/plan.md#g8-entry-993). Trên cùng SHA, kiểm riêng nháp đang lưu, lưu lỗi và lưu thành công. Giữ tiến độ mẫu tách khỏi mức thành thạo của tác giả.

T2 sau khi T1 và #985 đã squash vào dev. Nhánh feat/sample-tour-entry, nền dev 9741b083b83d15d754a0d14c62f2067b38a541bd.
Refs #980

Kiểm đường vào, PDF, bàn phím, đổi ngôn ngữ và đăng nhập giả lập. Giữ bản thảo khi quay lại Workspace. Bổ sung CI và hướng dẫn.
Dự toán 470 dòng cả tài liệu, tối đa 499. Chạy test mới trên nền rồi chạy lại sau thay đổi.
    cd frontend && node tests/sample-tour.browser.cjs
Kỳ vọng ban đầu — Thiếu liên kết dùng thử. Sau thay đổi toàn bộ ca phải qua.
Kiểm thêm hồi quy liên quan trên SQLite hoặc Chrome cách ly. Không dùng dữ liệu thật, không gọi AI.
Dừng nếu mất nội dung, đổi sai thứ tự hoặc phát sinh ghi ngoài dự kiến. Khi cần, hoàn tác theo thứ tự ngược phụ thuộc bằng PR và chạy lại hồi quy trên nền trước đó.
Đối chiếu nền đỏ 44709ad0cec777279bbd6ae4d751cfb1b79208ed với nền sau S2. Không đổi frontend, CI hay hướng dẫn tour. Kiểm lại toàn bộ luồng trên nền mới.
Đã cập nhật từ a6742c16d75f98176d63ee34b09cf6cdcf1359b2 sau #977 và #978. Kiểm lại trên nền mới.
Đồng bộ sau #975 từ 7170f9718740b3da4f389717eca535b0f7082435. Không đổi frontend hoặc CI. Xác minh PDF và mẫu trên nền mới.
