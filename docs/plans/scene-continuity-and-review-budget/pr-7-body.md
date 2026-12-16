## 7. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Giữ đối chiếu có căn cứ khi đề xuất vượt quyền tác giả

`fix/keep-evidenced-critic-checks-without-unsafe-advice` → dev · Dự kiến 380 dòng thêm và xóa

Refs #356 · Nền ___

Tách câu gợi ý không an toàn khỏi kết luận có căn cứ. Không đổi câu hỏi chưa rõ thành yêu cầu thêm thoại. Kiểm lại đủ thẻ, trích nguyên văn và quyền tác giả. Không gửi Critic khi Story Plan còn ghi chú hệ thống yêu cầu tác giả chọn diễn biến.

- `python -B -m pytest -q tests/test_critic_optional_advice.py` · đỏ ___ · xanh ___
- Backend, frontend, mobile và môi trường cô lập ___
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ___
- Ghi kết quả nghiệm thu trước khi dùng `Closes #356`.
