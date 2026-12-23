# Kiểm hành động chuẩn bị và vật có sẵn trước Writer

Closes #725

- Khi tác giả đã khóa người bấm dừng, giữ tín hiệu của người kia ngay trước mốc cắt, kể cả khi hai người cùng có mặt trong một câu.
- Giữ người góp tay trong lúc thực hiện phần việc đã chốt. Phân biệt một người ngồi cạnh với một người đã thao tác.
- Chặn đúng cảnh khi hành động chuẩn bị mới là mục đích hoặc khi dùng vật trái yêu cầu có sẵn. Dùng cơ chế sửa có giới hạn hiện tại, giữ nguyên cảnh đã đạt.
- Giữ cảnh có chuyển động về đúng vị trí được chiếu sáng khi cảnh trước cần sửa, kiểm hướng bằng chính mệnh đề di chuyển.
- [Kế hoạch](plan.md) gồm kiểm đối chứng, test hồi quy, rà diff và kiểm staging trên bản ghép. Đối chiếu riêng kết quả kỹ thuật, mốc v1 và thời lượng. Bằng chứng chi tiết ở thân PR.
- Khi mẹ nhìn sang con, tên người được nhìn chưa chứng minh người đó đã góp tay. Giữ đúng cử chỉ, chỉ khôi phục phần việc đã có ở kế hoạch khi đúng người và duy nhất một chiếc áo.
- Kiểm lời nhờ có tên người nghe trước khi chuyển vật. Chặn lời đáp chưa rõ ngay ở dàn cảnh để Writer không phải thêm một lượt nhắc lại.
