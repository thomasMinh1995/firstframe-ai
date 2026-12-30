Refs #356
Refs #353

## Giữ thẻ chính và thẻ liên quan tách biệt

Nhánh `fix/critic-related-source` vào dev từ `45c5ccb756657ace9fed3e5dc7e6225799705bfa`.
Ca 02 trên af167c68 có cùng mã ở thẻ chính và thẻ liên quan. Nhận xét còn chứa mã nội bộ. Giữ chặn cả hai lỗi. Không đổi dữ liệu tác giả, không tự sửa bản ghi cũ và không thêm lượt Critic.

### Phát lại và kiểm chứng

- Trước sửa, khóa yêu cầu của bước lập kế hoạch và Critic đều khớp với dữ liệu lưu của ca 02. Phát lại trả về `invalid_card` vì thẻ liên quan trùng thẻ chính. Lỗi 503 xảy ra ở các lượt khác.
- Với Gemini, `related_source` chọn `none` hoặc `first_support`. Nếu cần hai thẻ, lấy đúng phần tử đầu tiên trong `supporting_card_ids` của quyết định được nhận xét. Không dò qua danh sách để tìm thẻ thay thế. Khi kiểm liên tục giữa các thẻ, vẫn phải dẫn đúng cặp lân cận. Chỉ dẫn mới làm thay đổi dấu kiểm `gemini_plan_review`.
- Khóa yêu cầu Critic thay đổi sau sửa. Tách mô phỏng khỏi phát lại. Bản ghi cũ có thẻ trùng vẫn bị chặn. Khi mô phỏng hai thẻ đúng nhưng giữ lời nhận xét lộ mã, bộ kiểm xuất bản vẫn chặn. Khi mô phỏng cả cách chọn thẻ và lời nhận xét hợp lệ, ứng dụng trả về góp ý `mismatch` với hai nguồn đúng thứ tự. Chưa chứng minh Gemini sẽ tự sinh đúng hai phần này trên staging.
- Kiểm hồ sơ có thẻ chính tường minh, thẻ chính lấy từ quyết định và định dạng mới. Kiểm cả yêu cầu thường, luồng streaming và khôi phục. Khi hồi quy, giữ bản đang chạy, hoàn tác bằng PR riêng và kiểm lại nguồn, nháp và quyền tiếp tục.

### Giới hạn

Dùng Python 3.13, SQLite tạm và tắt mạng cho phần phát lại. Hai lượt BK-07 giữ 7/7 nhãn, nhận xét và nội dung hiển thị. Bộ mở rộng giữ 3/4 nhãn, còn `gate-question`. Không dùng ca giữ kín để sửa prompt. Không mở nghiệm thu, chưa đóng issue.

### Kết quả ngoại tuyến

- Bảy tệp kiểm thử trong kế hoạch, cùng bộ 274 ca. Trên nền sạch có 16 ca trượt và 258 ca đạt. Sau sửa đạt 274/274.
- `python -m pytest -q -rs -n 6 --dist worksteal` đạt 11.476, bỏ qua một kiểm thử hợp đồng cũ và có bảy cảnh báo. Ca kiểm thứ tự hai trích dẫn được bổ sung và chạy trong nhóm 274 ca sau khi khởi động bộ đầy đủ.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build` đạt 62 nhóm frontend. `pnpm test:browser:screenplay-mobile` đạt 62/62 ở 320 và 390 px. Chỉ dùng fixture cục bộ.
