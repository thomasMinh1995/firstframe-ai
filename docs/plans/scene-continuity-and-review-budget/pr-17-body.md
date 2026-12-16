## 17. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Gắn hành động giữ liên tục vào lúc khâu và tránh lặp thao tác chuẩn bị

`fix/keep-continuous-support-through-the-stitch` → dev · Dự kiến 410 dòng thêm và xóa

Refs #297 · Nền ___

Tái hiện trường hợp giữ một phần áo rồi tiếp tục giữ gần vị trí đang khâu. Chỉ ghép khi cùng người, cùng vật và đúng hành động, không suy diễn khi có mâu thuẫn. Bảo toàn phần phối hợp tại bàn giao dàn cảnh, phân biệt xỏ chỉ với khâu và tránh lặp thao tác đã xong. Ưu tiên phản ứng có đối tượng thay vì các động từ cụt. Kiểm hai điểm cắt và độ dài từng cảnh.

- `python -B -m pytest -q tests/test_continuous_support.py` · đỏ ___ · xanh ___
- Backend, frontend, mobile và môi trường cô lập ___
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ___
- Chờ nghiệm thu trước khi dùng `Closes #297`.
