## Bàn giao Maintenance Bot

Closes #428

- Đối chiếu 3/3 deploy, 4/4 mốc hẹn giờ, các ca thử lỗi, giao dịch main và tag. Tách số liệu staging khỏi kiểm thử cách ly.
- Cập nhật hướng dẫn xử lý khóa bận, SCP gián đoạn, dung lượng thấp, rollback, lịch systemd và cách đọc hai kết quả deploy và dọn.
- Ghi rõ quyền mặc định tắt, các điều kiện duyệt từng lượt, thu hồi phiên và thử phục hồi từ bundle lẫn tag.

## Kiểm tra trước PR

- RED/GREEN N/A vì chỉ sửa Markdown. Hồ sơ ở `docs/plans/maintenance-bot-acceptance/acceptance.md` kèm [bằng chứng đồng bộ](https://github.com/thomasMinh1995/firstframe-ai/issues/504).
- 73 ca staging đạt, 1 ca Docker dành cho runner GitHub. Đồng bộ 42/42 ca đạt. Hai kho Git thử đều qua fsck và khớp SHA, cây Git. Không nạp dotenv, không dùng DB thật.
- Xác minh liên kết nội bộ, 37 đích GitHub, cú pháp shell, thông tin biên nhận và trạng thái bốn khóa.
- Frontend cài theo package-lock. Typecheck, lint, 44 bộ test, build và kiểm diff đạt.
- Thay đổi 5 tệp tài liệu, tổng 273 dòng gồm thêm và xóa. Không sửa workflow, WIF, timer hoặc quyền ghi. PR nháp chờ duyệt riêng trước khi merge.
