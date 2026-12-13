Closes #357

## Nhận cùng điểm dừng khi tiếng Việt có dấu tách rời

- `fix/check-vietnamese-scene-cuts-across-unicode-forms` → dev ở `03b988b0d74db555b6a3a431be62f67e95a814f8`, dự toán 282 dòng. Thực tế 205 dòng.
- Đối chiếu chỉ dẫn và động tác dừng tay theo cùng dạng Unicode. Dùng cùng chỉ số khi xét phủ định. Giữ nguyên câu, dấu, xuống dòng, lời khóa và dữ liệu tác giả. Chặn cảnh cuối sai mốc buông tay trước khi chuyển sang Writer tự do. Khi có câu khóa, vẫn kiểm câu cuối theo luồng riêng.
- Đỏ trên `03b988b` với `python -m pytest -q tests/test_vietnamese_cut_normalization.py` có 41 lỗi trong 60 ca. Hai dạng dấu khác kết quả cho cùng động tác, lặp hoặc sai người lọt qua, chỉ dẫn bị bỏ sót và cảnh cuối có thể được gửi viết tự do. Sau sửa đạt 60/60. Khi tự rà, phát hiện hai kiểm thử cũ về động tác nhìn trước câu khóa bị chặn nhầm. Đã sửa điều kiện, giữ nguyên kỳ vọng. Đạt 1.157 ca liên quan.
- Trên sáu bản trung gian có dấu tách rời đã lưu, số trường hợp kiểm khác với bản NFC giảm từ 4 xuống 0. Chiếc khóa kéo vẫn bị chặn khi mất câu cuối. Khi đã phục hồi câu khóa, bộ kiểm nhận đúng hai lần kéo và mốc dừng ở câu 4, còn cần lượt kiểm mới. Ca 4 và A/B vẫn bị chặn. Không dùng phép phát lại ngoại tuyến thay kết quả staging.
- Thử ngoại tuyến trên 69 cảnh có nguồn. 46 cảnh qua kiểm cục bộ, yêu cầu lớn nhất 9.964 byte theo `request_context_size`. 17 cảnh không qua kiểm dàn cảnh và 6 dừng vì `SceneSourceConflict`. Không đổi prompt hay giới hạn ngữ cảnh.
- Checkout tạm không có dotenv hay DB thật. Chạy với `PYTHON_DOTENV_DISABLED=1`, SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2545, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`. Chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 bộ. Kiểm trình duyệt 320 px và 390 px đạt 48/48. Đã trả hai tệp Next tự sinh về bản gốc. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh. Giữ [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) nháp trong lúc chờ nghiệm thu.
