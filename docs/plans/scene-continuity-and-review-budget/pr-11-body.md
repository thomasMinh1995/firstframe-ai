## 11. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Giữ nhịp diễn phù hợp bối cảnh và thoại có căn cứ trong phần thân

`fix/develop-performable-beats-without-anticipating-results` → dev · Dự kiến 435 dòng thêm và xóa

Refs #297 · Nền ___

Xem xét những câu thực hiện được đã bị loại, tránh cử chỉ lặp và nhận xét trước khi thấy kết quả. Phát triển phản ứng giữa hai nhân vật trong thời lượng cho phép, giữ câu kết cùng mốc cắt. Kiểm lặp, sai người, vật lạ và kết quả chưa xảy ra. Không thêm lượt Gemini để kéo dài.

- `python -B -m pytest -q tests/test_scene_development_order.py` · đỏ ___ · xanh ___
- Backend, frontend, mobile và môi trường cô lập ___
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ___
- Ghi kết quả nghiệm thu trước khi dùng `Closes #297`.
