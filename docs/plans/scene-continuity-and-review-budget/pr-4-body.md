## Phát triển phần thân trong thời lượng đã chọn

Refs #297 · `fix/develop-performable-beats-within-scene-budget` → dev · Nền ___ · Dự toán 430 dòng.

Tái hiện dồn chất liệu vào một vị trí và mất diễn biến sau ghép. Kiểm nhịp diễn sau lọc, phần thân, lượt đáp, thay đổi cách làm và im lặng. Giữ cắt tức thì. Không ép số câu hoặc chèn thời gian chờ.

- `python -B -m pytest -q tests/test_performable_scene_time.py` · Đỏ ___ · Xanh ___.
- Kiểm hồi quy, đối chứng và môi trường cách ly ___
- Frontend, mobile, diff và số dòng ___
- Phiếu đóng khi đủ nghiệm thu `Closes #297`.
