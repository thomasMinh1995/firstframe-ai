## Rà soát theo cảnh với Gemini và kiểm đủ từng khối

Refs #470 · `fix/batch-gemini-screenplay-review-by-scene` → dev · Nền ___ · Dự toán 425 dòng.

Tái hiện một lần gửi cho mỗi khối. Kiểm nhóm, trần ngữ cảnh và đầu ra, thứ tự, mã nguồn, thiếu/trùng/sai mã, phản hồi lỗi, ưu tiên quyết định tác giả và phục hồi. Hai phim ngắn hướng tới một yêu cầu cho mỗi cảnh.

- `python -B -m pytest -q tests/test_gemini_scene_review.py` · Đỏ ___ · Xanh ___.
- Kiểm hồi quy, đối chứng và môi trường cách ly ___
- Frontend, mobile, diff và số dòng ___
- Phiếu đóng khi đủ nghiệm thu `Closes #470`.
