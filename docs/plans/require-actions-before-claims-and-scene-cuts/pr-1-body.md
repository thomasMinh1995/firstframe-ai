Closes #725

## Thứ tự thao tác trước lời xác nhận và trước điểm dừng

- Nhánh `fix/require-actions-before-claims-and-scene-cuts` vào `dev`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/require-actions-before-claims-and-scene-cuts/docs/plans/require-actions-before-claims-and-scene-cuts/plan.md).
- Từ đoạn kiểm nhấc, đặt và buông tách khỏi #729, đối chiếu đúng vai, vị trí, điểm dừng và chống lặp lần đặt đã hoàn tất.
- Loại câu báo kết quả trước khi có hành động xác minh. Bảo toàn lời nguồn, lời hợp lệ, động tác và điểm dừng.
- Kiểm hồi quy trên nền và bản sửa, nhóm liên quan, frontend, mobile 320/390, diff, CI, phát lại và sáu ca staging. Chủ thể, dấu hiệu hành động, thứ tự và thời lượng được kiểm riêng.

Kiểm thêm trường hợp hành động và trạng thái tay tách câu, kể cả câu buông không xác định được đối tượng.
