Closes #357

## Đối chiếu lời xin phép và phát hiện thao tác bị lặp trước Writer

- `fix/verify-permission-and-repeated-actions-before-writer` → dev ở `b665c60ccfcc7e95a2d414090f6a44b05b3c8890`, dự toán 468 dòng. Thực tế 244 dòng.
- Dùng cùng cách nhận diện lời xin phép trực tiếp ở dàn cảnh và Writer. Giữ cử chỉ trước lời, đúng người, vai, nội dung được xin và sự đồng ý sau đó. Kiểm việc nhấn nút, đặt lại vật và chỉ đúng câu có trở ngại đến sớm.
- RED trên `b665c60` bằng `python -m pytest -q tests/test_scene_permission_sequence.py` có 31 lỗi trên 75 ca. Các lỗi gồm bỏ sót lời xin đi cùng cử chỉ, nhầm việc chỉ vì chung động từ, đếm sai thao tác và chỉ sai vị trí sửa. GREEN cùng 75 ca đạt, 836/836 kiểm thử liên quan đạt.
- Phát lại sáu dàn cảnh đã lưu ở `201cfd2`. A nhận được lời xin nhưng vẫn dừng do lặp thao tác, cần sửa riêng cảnh đầu. B trỏ tới câu có trở ngại trước lần thử, giữ nguyên câu chốt. Chưa có phản hồi mô hình cho các yêu cầu đã thay đổi. Chỉ nghiệm thu trên lượt mới.
- Đối chiếu từ đầu của đối tượng khi brief nêu rõ. Các diễn đạt đồng nghĩa khác vẫn có thể cần kiểm lại. Không tự chèn lời cho cảnh im lặng.
- Checkout tạm không có dotenv hay DB thật. Chạy với `PYTHON_DOTENV_DISABLED=1`, SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2394, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`. Chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 bộ. Kiểm trình duyệt 320 px và 390 px đạt 48/48. Đã trả hai tệp Next tự sinh về bản gốc. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh. Giữ [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) nháp trong lúc chờ nghiệm thu.
