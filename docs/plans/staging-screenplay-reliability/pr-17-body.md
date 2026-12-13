Closes #357

## Giữ nhịp tương tác và xưng hô đúng khi triển khai cảnh

- `fix/ground-scene-reactions-and-dialogue-in-the-brief` → dev ở `f7b2d9aa16c1fad13cdfe5a980751a4957734522`, dự toán 475 dòng. Thực tế 386 dòng.
- Dùng tối đa hai câu mở đầu ngắn làm ngữ cảnh cho cảnh đầu thiếu phần thoại. Ưu tiên cử chỉ đáp lại đúng đối tượng. Giữ riêng lời nói và tên người nói, chỉ bỏ tên chép lặp ở lời tự đề nghị khớp xưng hô và công việc. Kiểm lời mời thử trước hành động, giữ nguyên câu kết và quyền im lặng.
- RED trên `f7b2d9a` bằng `python -m pytest -q tests/test_performance_and_conversation.py` có 25 lỗi trên 57 ca. GREEN cùng 57 ca đạt. Lần đầu chạy toàn bộ phát hiện thay một phản ứng hợp lệ ở cuối bằng cử chỉ chung. Đã sửa và giữ nguyên kỳ vọng cũ. Kiểm lại 152 ca diễn xuất và 978 ca liên quan đều đạt.
- Phát lại ngoại tuyến phản hồi Writer có sẵn từ #399. Phim 1 giữ lời tự lo trước khi bố giúp. Phim 2 loại lời mời mặc thử không có trong dàn cảnh. Phim 3 không so được phần thoại do dàn cảnh cũ không qua kiểm mới và cấu trúc trả về khác. Không dùng các lượt này để tính điểm chạy mới.
- Dựng 43 yêu cầu Writer từ hồ sơ lưu, gồm 26 yêu cầu ở cảnh không bị chặn cục bộ, tối đa 9.901 byte trong 26 yêu cầu ấy. Không nới ngưỡng 12.000 byte, không đếm số lời thay cho thời lượng. Đợi đủ sáu ca sinh mới để kết luận về kịch bản.
- Checkout tạm không có dotenv hay DB thật. Chạy với `PYTHON_DOTENV_DISABLED=1`, SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2451, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`. Chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 bộ. Kiểm trình duyệt 320 px và 390 px đạt 48/48. Đã trả hai tệp Next tự sinh về bản gốc. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh. Giữ [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) nháp trong lúc chờ nghiệm thu.
