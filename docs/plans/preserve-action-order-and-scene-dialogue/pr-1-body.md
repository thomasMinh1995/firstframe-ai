## Kiểm hành động và thoại khi chuyển từ dàn cảnh sang kịch bản

Closes #725
Refs #330, #297, #353

- Nhánh `fix/preserve-action-order-and-scene-dialogue` vào `dev`. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/preserve-action-order-and-scene-dialogue/docs/plans/preserve-action-order-and-scene-dialogue/plan.md).
- Phân biệt người thực hiện, lời xin phép, cách chuẩn bị và mục đích của tín hiệu. Giữ đúng cảnh đã đạt khi tự sửa. Một động tác nhấc phải đi tới động tác đặt trước khi buông.
- Giữ cử chỉ và lời nói trực tiếp một lần. Lọc lời xin đi lấy vật mà người nghe vừa cầm. Giữ nguyên câu kết, lời gián tiếp và quyền im lặng.
- Đỏ trên `16a1025` và `9610f9e` với `cd backend && python -B -m pytest -q tests/test_action_order_and_scene_dialogue.py`. Cùng 32 lỗi, 27 đạt. API giữ nhầm cảnh 1 và 2.
- Xanh với cùng lệnh trên hai nền, 59/59 đạt. API chỉ nhận lại cảnh 1 và giữ nguyên cảnh 2, 3. Nền đầu có 5.781 test backend đạt với `python -B -m pytest -q`.
- Checkout riêng, tắt dotenv, SQLite tạm. Chrome 56/56 với fixture Workspace, gồm 28 bài ở mỗi khổ 320/390 px. Frontend đạt 50 bộ khi chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Đối chiếu `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Lượt đầu có 378 dòng thêm và 34 dòng xóa. Kiểm lại cả PR sau cập nhật.
- Sinh dàn cảnh mới cho sáu brief gốc trên staging bằng Gemini Developer không gắn billing. Báo riêng bằng chứng metric v1 và Langfuse, giữ dữ liệu kiểm cuối ngoài Git.
