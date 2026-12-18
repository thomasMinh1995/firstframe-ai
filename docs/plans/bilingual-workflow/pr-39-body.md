# Giữ vai, đồ vật và trình tự hành động

Closes #591

Giai đoạn 2 · [Công việc 39](giai-doan-2.md) · `fix/bilingual-scene-continuity` → `dev` · nền thực hiện `___` · sau PR 35, 37, 38 · dự toán 460 dòng.

Đối chiếu quan hệ người nói và người nghe, đồ vật, trạng thái cuối cảnh trước và phủ định. Áp dụng quy tắc ngôn ngữ khi có đủ căn cứ, tôn trọng xưng hô được chỉ định. Tách ca lặp hợp lệ với lặp do mô hình. Không tự viết hộ khi thiếu bằng chứng. Phạm vi chính gồm application/scene_dialogue.py, short_film_beats.py, screenplay_composition.py, screenplay_writing.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_screenplay_actor_identity.py, test_request_and_reply_ownership.py, test_response_beats.py, test_multiscene_writing.py, test_bilingual_continuity.py mới.
- **RED dự kiến** — Người mẹ gọi con là Mother hoặc lặp động tác đặt cùng vật khi nguồn chỉ có một lần.
- **GREEN cần đạt** — Kiểm được vai và thứ tự khi tác giả đã nêu rõ, giữ phủ định và điểm dừng. Chạy mẫu giữ kín và đối chiếu thủ công cả hai chiều. Không chặn lời gọi hợp lệ trong trích dẫn.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
