# Streaming UI 31 · Giữ một hành động trước câu kết

Refs #824

Nhánh `fix/stream-closing-gesture` từ `origin/dev` tại `a0f0a8f6dfa8dfdd37078c2042cba4158df422f6`, đích `dev`. Theo sau PR 29 và bản staging #831. Dự toán 280 dòng, tối đa 499. [Bằng chứng staging](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8095888914) có hành động kéo ghế lặp trong Story plan và cảnh báo người nói ở dàn cảnh. Không có dàn cảnh thô để khẳng định nguyên nhân.

## Phạm vi và tiêu chí

- Từ mẫu Vải đầu mùa của README, giữ Huy đặt vải, xoa tay trước khi mẹ kéo ghế và nói đúng câu kết. Không thêm lời đáp hoặc lặp động tác giữa phần kết do planner tạo và lời dẫn của tác giả.
- Kiểm cả dàn cảnh cần ghép câu và dàn cảnh đã có câu. Writer giữ một hành động, một câu thoại đúng nhân vật, không đưa từ dẫn thoại vào khối hành động.
- Chỉ xử lý động tác có chủ thể rõ. Giữ chặn sai người, chen hành động, phủ định, sai loại câu và sai điểm dừng. Không xóa hành động khác, địa điểm khác hay chỉ dẫn lặp có chủ ý. Không sửa prompt, schema, cờ, quota hoặc cơ chế thử lại.

## Kiểm tra

1. Từ backend chạy `python -m pytest -q tests/test_stream_closing_gesture.py` trên SHA nền rồi trên nhánh sửa. Đỏ khi lặp hành động hoặc loại lời dẫn đúng. Xanh khi đủ hành động theo thứ tự và giữ các kiểm tra âm.
2. Kiểm bộ hồi quy backend, sau đó từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, browser mobile 320/390 và SI-03 theo [runbook](../../testing/streaming-rollout.md).
3. Checkout cách ly, SQLite tạm, tắt dotenv. So sánh xác định trên cùng fixture và provider giả, không thay tham số sinh. 0 request Vertex, 0 token thật, 0 phí mới. Không dùng kết quả giả để kết luận chất lượng model. Kiểm diff, tự review, CI. Sau khi được duyệt merge và ngân sách riêng mới kiểm lại #824 trên staging với ba khung nhìn.

## Kết quả cục bộ

- Cùng 30 ca trên nền và ứng viên. Nền trượt 10 ca về ghép lời, lặp hành động, kiểm dàn cảnh và điểm dừng. Bản sửa đạt 30/30, gồm đối chứng khi đổi cả trường người nói lẫn diễn tiến, kiểm API dàn cảnh và Writer giả. Nguồn giữ nguyên.
- Từ backend chạy `python -m pytest -q tests/test_stream_closing_gesture.py tests/test_*outline*.py tests/test_*story_turn*.py tests/test_critic_optional_advice.py tests/test_performed_action_order.py tests/test_scene_repair_evidence.py tests/test_scene_development.py tests/test_scene_dialogue_timing.py tests/test_*short_film*.py tests/test_*staging_scene*.py`. Đạt 1.031 ca, có 7 cảnh báo tuần tự hóa Pydantic trong các fixture lời thoại.
- Chuỗi kiểm frontend ở trên đạt. Chrome 159, SQLite tạm, `pnpm test:browser:screenplay-mobile` đạt 62/62 và `node tests/draft-live.browser.cjs` đạt 8/8. Ở 320 px, độ lệch tuyệt đối khi cuộn lên và tạm dừng thủ công là 0,047 và 0,406 px. Ở 390 và 1280 px đều 0 px. SI-03 dùng luồng giả riêng.
- Không suy ra kết quả dàn cảnh của Vertex từ fixture. Cần kiểm lại trên staging sau khi đủ quyền với một lượt nháp ở ba kích thước, xác minh có viết cảnh và giữ vị trí khi chuyển cảnh.
