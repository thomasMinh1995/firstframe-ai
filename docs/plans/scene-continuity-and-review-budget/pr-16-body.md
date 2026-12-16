## 16. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Chặn đề xuất kể thêm sau câu kết dù Critic tự đánh giá là hợp lệ

`fix/check-critic-suggestions-against-the-final-cut` → dev · Dự kiến 245 dòng thêm và xóa

Refs #356 · Nền ___

Cố định một góp ý thêm diễn biến sau câu cuối. Đổi riêng nhãn tự chấm của Critic trong phép thử ngoại tuyến để tái hiện điểm yếu. Xác thực tại chỗ trước công bố. Không cản góp ý đặt chi tiết trước câu hỏi, bỏ phần thừa hoặc trường hợp tác giả mở. Giữ kiểm nguồn, BK-07 và không gọi thêm mô hình.

- `python -B -m pytest -q tests/test_critic_final_cut.py` · đỏ ___ · xanh ___
- Backend, frontend, mobile và môi trường cô lập ___
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ___
- Chờ nghiệm thu trước khi dùng `Closes #356`.
