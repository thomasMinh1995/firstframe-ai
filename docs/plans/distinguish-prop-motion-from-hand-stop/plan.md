# Đúng người, mỗi hành động và câu thoại chỉ xuất hiện một lần

[PR #757](https://github.com/thomasMinh1995/firstframe-ai/pull/757) cho [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725), nhánh `fix/distinguish-prop-motion-from-hand-stop` vào `dev`, gốc `0250f46`. [Mẫu PR](pr-1-body.md). Dưới 500 dòng thêm và xóa gồm mã, kiểm thử và tài liệu.

## Thứ tự xử lý

1. Khi con trượt kẹt giữa hai lần kéo, không tính vật đứng yên là lúc nhân vật dừng tay. Chặn thiếu lượt kéo, người dừng sớm, lặp mốc hoặc thêm việc sau mốc. Kiểm cả dàn cảnh và Writer.
2. Giữ ánh nhìn và cử chỉ của người nói, lời nhờ và lời nhận đúng một lần trước khi cùng nhấc. Khi “nói rằng” hay “đáp lại rằng” không đủ căn cứ chuyển sang thoại, giữ lời kể, loại câu tùy chọn lặp nguyên ý đã nói. Giữ lời mới khác nội dung.
3. Tách từ #729 kiểm lời đề nghị lấy dụng cụ người kia đã cầm. Đối chứng vật thứ hai, vật khác, sai vai, phủ định, đã trả, nhầm tên dụng cụ với động tác.
4. Chấp nhận cúi người trước khi chính người đó đặt đúng vật, đúng trạng thái. Chỉ nối đại từ với vật vừa được nhấc trong cùng hành động. Vẫn đòi hỏi chuyển động trước trở ngại, không cho người khác làm thay.
5. Bắt mốc chạm bị lặp dù vùng được nêu trước mặt đỡ. Ở cả hai lượt, chỉ biến động tác đặt thành đưa tới khi đúng vật, vùng và mặt đỡ. Giữ nguyên nếu mới dự định, sai bề mặt hay sai vùng.
6. Phát lại mẫu “nói với [người nghe] rằng…” từ kiểm thử bổ sung trên `d6f3098`. Chỉ giữ một lần lời đã nói với người cùng cảnh. Kiểm trường hợp chưa nói, khác ý, đang dẫn lời người khác. So với dev `6c631ad` rồi ghép và nghiệm thu lại sáu ca.
7. Từ `ad101f8`, kiểm thêm “đáp lại lời [người nghe] rằng” trước khi sửa. Giữ câu trả lời một lần và đừng chặn câu người đó chưa nói. Tính cả thay đổi này dưới 500 dòng.

## Kiểm chứng

- Ở `b10389c`, 58/58 bài hồi quy, 924 bài liên quan và [CI](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51255699403) đã đạt. Dùng hai dàn cảnh cũ xác minh chỉ câu 6 dừng tay. Hai câu phối hợp từ hai lần còn một, không đổi khối cuối.
- Ở `bd0d509`, 132 bài qua riêng. Ba bài gọi thẳng hàm thử lại vướng thay đổi tham số khi ghép #745. Chuyển các bài tiếp xúc sang API sinh dàn cảnh để kiểm đầu ra lẫn số lượt, không phụ thuộc chữ ký hàm nội bộ.
- Từ backend chạy `python -B -m pytest -q tests/test_slider_and_hand_stop.py tests/test_reported_exchange.py tests/test_action_before_stop.py` trên dev `15ba4c222100032edd13d9cdccbb039bbe91e5b6`, PR riêng và bản ghép. Dùng SQLite tạm. Kiểm các nhóm liên quan, toàn bộ pytest, Chrome 320/390, frontend `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và CI theo SHA.
- Ghép riêng với #729 và #745. Phát lại dữ liệu cũ và các biến thể sai vai, sai thứ tự, lặp và vượt mốc. Tạo sáu dự án mới trên VM staging, không góp ý thủ công, Gemini không gắn billing. So [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md), Langfuse, thời lượng và văn bản ở từng bước tới PDF. Giữ dữ liệu từng ca ngoài Git.
