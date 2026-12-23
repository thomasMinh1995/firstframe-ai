## Giữ hành động và thoại trước điểm dừng

Closes #725
Refs #330, #297, #353

Nhánh `fix/preserve-action-order-and-scene-dialogue` vào `dev`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/preserve-action-order-and-scene-dialogue/docs/plans/preserve-action-order-and-scene-dialogue/plan.md).
- Kiểm thứ tự, đúng người trao, nhận và tự phát, đặt trước khi buông, thoại chỉ nói một lần.
- Chạy hồi quy, pytest, frontend, Chrome 320/390, CI đúng SHA và sáu brief v1 trên VM staging. Đối chiếu Langfuse và thời lượng, tắt billing Gemini.
