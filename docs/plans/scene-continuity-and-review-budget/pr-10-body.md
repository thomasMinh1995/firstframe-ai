## 10. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Ghép đóng góp của người con ngay trong việc hai người đang làm

`fix/keep-shared-actions-at-their-story-beat` → dev · Dự kiến 410 dòng thêm và xóa

Refs #297 · Nền ___

Giữ hành động có chứng cứ từ phản hồi thô trong đúng nhịp đã chốt, trước lần kéo thử hoặc trước khi đặt áo. Phân biệt hỗ trợ với kết quả. Đưa tín hiệu này tới dàn cảnh trong cùng cảnh. Khi thiếu căn cứ, không tự dựng hành động hoặc xoá âm thầm.

- `python -B -m pytest -q tests/test_simultaneous_support.py` · đỏ ___ · xanh ___
- Backend, frontend, mobile và môi trường cô lập ___
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ___
- Ghi kết quả nghiệm thu trước khi dùng `Closes #297`.
