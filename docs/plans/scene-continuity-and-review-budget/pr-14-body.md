## 14. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Giữ hành động phối hợp trước khi đặt đồ và trước khi thử chung

`fix/keep-the-response-with-the-work-it-supports` → dev · Dự kiến 407 dòng thêm và xóa

Refs #297 · Nền ___

Tái hiện mất nhịp chuẩn bị khi con giữ vải để ba kéo và đặt hành động phối hợp sau khi mẹ đã đặt áo. Phân biệt đặt tay với đặt áo, việc thực sự diễn ra với mục đích. Giữ người, vật và thứ tự theo nguồn. Chặn suy diễn khi câu mơ hồ, từ chối hoặc ngược ý tác giả. Đối chiếu với dàn cảnh và Writer.

- `python -B -m pytest -q tests/test_work_response_timing.py` · đỏ ___ · xanh ___
- Backend, frontend, mobile và môi trường cô lập ___
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ___
- Chờ nghiệm thu trước khi dùng `Closes #297`.
