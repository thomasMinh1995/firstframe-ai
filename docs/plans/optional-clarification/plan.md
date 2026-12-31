# P0 · PR 03 · Làm rõ tùy chọn

[Issue #959](https://github.com/thomasMinh1995/firstframe-ai/issues/959) · `feat/optional-clarification` → `dev` · `c79c96c5d947787a2057b9299d25d79335f57230`.
Dự toán 230–390 dòng. [Thân PR](pr-3-body.md) dùng Refs để giữ bước nghiệm thu P0. Review riêng với #954 và #958. Kiểm tích hợp thêm với #958 trên bản sao cục bộ.

1. Khi quay lại Chất liệu, tiếp tục kịch bản, dàn cảnh hoặc khung hiện có. Giữ sáu mục, đánh dấu Làm rõ tùy chọn và tránh dùng lại câu hỏi khi nguồn đã đổi.
2. Tour và hướng dẫn chỉ điều hướng. Giữ tiến độ cũ khi còn hợp lệ. Bỏ qua Làm rõ khi tác giả đã có bản tự viết. Vẫn cho chủ động dùng AI và xử lý lỗi lưu.
3. Kiểm thử dự án Vải đầu mùa qua fixture cục bộ. Thử bàn phím và menu di động, không có lệnh ghi khi xem hướng dẫn. Kiểm v2–v4 và hai ngôn ngữ.
4. Trước sửa, chạy `node tests/optional-clarification.cjs "$compiled"` với mã đã biên dịch từ `c36eb3da`. Tour trả về Chất liệu thay vì Story plan. Phần frontend không đổi khi cập nhật nền lên `c79c96c5`. Chạy lại cùng ca sau sửa, chuỗi frontend, tour và hồi quy trình duyệt.

Dừng nếu mất nội dung, đi sai dự án hoặc có yêu cầu AI ngoài lựa chọn. Có thể hoàn tác PR và kiểm tra lại bản đã lưu cùng tiến độ hướng dẫn. Không đổi API hay định dạng lưu.

## Hồi quy khi kiểm tra PR

- `dev` cập nhật lên `391579d2` qua #961, chỉ đổi backend và tài liệu. Giữ điểm tách nhánh ban đầu. Đối chiếu diff ba chấm và chạy lại CI trên PR.
- Chrome Linux 320×740 tại `059f25a6` đặt dòng đầu ô nhập dưới đáy 6 px. Rút gọn lời nhắc, ẩn tiêu đề phụ ở chiều rộng tối đa 360 px khi đã có cả hai nút. Kiểm lại bằng `node tests/authentication.browser.cjs`.
- Tại `786af93b`, ca tour cũ có thể nhấn Enter trước khi tiêu đề nhận focus. Chờ đúng tiêu điểm ở từng bước rồi kiểm lại bằng `node tests/contextual-guide.browser.cjs`. Giữ kiểm tra chỉ GET, không đổi thời gian chờ.
