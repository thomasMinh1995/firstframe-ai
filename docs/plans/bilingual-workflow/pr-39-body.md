# Giữ vai, đồ vật và trình tự hành động

Closes #591

Giai đoạn 2 · [Công việc 39](giai-doan-2.md) · `fix/bilingual-scene-continuity` → `dev` · nền thực hiện `8d06dde4b964aa60995901109a7490c4d3997494` · sau PR 35, 37, 38 · dự toán 460 dòng.

Đối chiếu quan hệ người nói và người nghe, đồ vật, trạng thái cuối cảnh trước và phủ định. Áp dụng quy tắc ngôn ngữ khi có đủ căn cứ, tôn trọng xưng hô được chỉ định. Tách ca lặp hợp lệ với lặp do mô hình. Không tự viết hộ khi thiếu bằng chứng. Phạm vi chính gồm application/scene_dialogue.py, short_film_beats.py, screenplay_composition.py, screenplay_writing.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_screenplay_actor_identity.py, test_request_and_reply_ownership.py, test_response_beats.py, test_multiscene_writing.py, test_bilingual_continuity.py mới.
- **RED dự kiến** — Người mẹ gọi con là Mother hoặc lặp động tác đặt cùng vật khi nguồn chỉ có một lần.
- **GREEN cần đạt** — Kiểm được vai và thứ tự khi tác giả đã nêu rõ, giữ phủ định và điểm dừng. Chạy mẫu giữ kín và đối chiếu thủ công cả hai chiều. Không chặn lời gọi hợp lệ trong trích dẫn.
- [x] RED trên 8d06dde có 15/44 ca đầu trượt, thêm 19 ca về điều cấm, từ xưng hô, lời trích và phạm vi từng cảnh. GREEN 776 ca backend gồm 63 ca mới, 7 cảnh báo Pydantic từ fixture thoại. Đối chiếu thêm 32 cặp giao diện qua HTTP trước bước nhãn PDF. Phát lại 2 ca chẩn đoán và 16 ca L cho cùng kết quả bước dừng như trước thay đổi. Chỉ kết luận trên câu trực tiếp, vai và đồ vật nhận biết được. Không suy diễn đại từ hay dịch lại lời đã chốt. Bộ H tiếp tục giữ kín đến lần chốt đánh giá ở phần 44. Có kiểm screenplay-context.browser.cjs.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Kiểm thêm writing-language.browser.cjs. Tổng +461 / −2. Xem SHA và kiểm tra CI tại PR.
