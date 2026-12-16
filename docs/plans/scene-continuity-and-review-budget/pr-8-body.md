## 8. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Làm rõ phản ứng trong phần thân trước điểm dừng

`fix/guide-story-turn-before-locked-actions` → dev · Dự kiến 360 dòng thêm và xóa

Refs #297 · Nền ___

Phân biệt phản ứng có thể thực hiện bên trong hành động đã duyệt với tình tiết cần tác giả quyết định. Hướng dẫn lập kế hoạch thể hiện vai trò của người nhận trước khi thao tác kết thúc. Không chèn phản ứng sau mốc, không tự điền thay khi mô hình trả trống.

- `python -B -m pytest -q tests/test_story_turn_guidance.py` · đỏ ___ · xanh ___
- Backend, frontend, mobile và môi trường cô lập ___
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ___
- Ghi kết quả nghiệm thu trước khi dùng `Closes #297`.
