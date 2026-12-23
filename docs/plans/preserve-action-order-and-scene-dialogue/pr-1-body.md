## Giữ hành động và thoại trước điểm dừng

Closes #725
Refs #330, #297, #353
- Nhánh `fix/preserve-action-order-and-scene-dialogue` vào `dev`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/preserve-action-order-and-scene-dialogue/docs/plans/preserve-action-order-and-scene-dialogue/plan.md). Kiểm người trao nhận kể cả khi miêu tả bàn tay, chỉ phát một lần kể cả qua mục phát lại, đặt trước khi buông và không lặp lời. #757 kiểm cử chỉ trước khi đặt vật và lời đề nghị lấy lại vật.
- Chạy hồi quy, pytest, frontend, Chrome 320/390, CI theo SHA và sáu ca trên VM staging. Đối chiếu Langfuse và thời lượng theo metric v1, Gemini không gắn billing.
