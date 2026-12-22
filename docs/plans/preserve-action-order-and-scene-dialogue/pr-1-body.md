## Kiểm hành động và thoại khi chuyển từ dàn cảnh sang kịch bản

Closes #725
Refs #330, #297, #353

- Nhánh `fix/preserve-action-order-and-scene-dialogue` vào `dev`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/preserve-action-order-and-scene-dialogue/docs/plans/preserve-action-order-and-scene-dialogue/plan.md).
- Kiểm người thực hiện, thứ tự nhấc, đặt rồi buông với cả tên riêng và đại từ. Ghép lời trực tiếp một lần, giữ cử chỉ và câu kết.
- Chạy hồi quy trước và sau, toàn bộ pytest, kiểm frontend và Chrome trên 320 và 390 px. Đối chiếu số dòng cùng CI ở đúng SHA.
- Nghiệm thu sáu brief v1 trên VM staging dùng Gemini Developer không gắn billing. Đối chiếu mốc hành động, thời lượng và Langfuse. Giữ hồ sơ từng ca ngoài Git.
