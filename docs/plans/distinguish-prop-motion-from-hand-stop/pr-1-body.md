## Giữ điểm dừng của người và chỉ nói mỗi câu một lần

Closes #725
Refs #729, #745

- Nhánh `fix/distinguish-prop-motion-from-hand-stop` vào `dev`, [kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/distinguish-prop-motion-from-hand-stop/docs/plans/distinguish-prop-motion-from-hand-stop/plan.md).
- Giữ hai lần kéo theo nguồn. Chỉ kết cảnh ở hành động dừng của nhân vật. Kiểm cả dàn cảnh và Writer.
- Đối chiếu cùng đầu vào, chạy kiểm hồi quy, toàn bộ backend, frontend và Chrome hai khổ mobile trong checkout Git với SQLite tạm.
- Tách lời thỏa thuận khỏi động tác của người nói. Tránh in lại lời kể bằng “rằng” cả khi nêu tên người nghe ở lời đề nghị hoặc đáp lời. Phát lại bản cũ song song với kiểm mới.
- Kiểm cử chỉ trước hành động dừng, cách gọi lại đúng vật đã nhấc và sai thứ tự của lời đề nghị lấy đồ đã cầm.
