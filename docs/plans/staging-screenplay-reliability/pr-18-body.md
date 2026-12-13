Closes #357

## Giữ đúng vai khi nói lời đề nghị và khi một người tự làm

- `fix/keep-requests-and-replies-with-the-right-speaker` → dev ở `b19b170087b08abab319d9a2cf28b9ef6523b754`, dự toán 438 dòng. Thực tế 206 dòng.
- Phân biệt mục đích của một người với việc phối hợp có hai chủ thể. Dùng cùng căn cứ cho lời xin gián tiếp ở dàn cảnh và khi dựng thoại. Chỉ đổi sang lời nói nếu có người nhìn, đúng người nghe, không có mệnh đề mơ hồ. Giữ cử chỉ trước câu xin và không suy ra lời đáp. Hướng dẫn nhiều câu diễn ngắn trong cùng phần tử trước hành động khi còn thời gian.
- RED trên `b19b170` bằng `python -m pytest -q tests/test_request_and_reply_ownership.py` có 14/34 ca đỏ. Vòng đầu đạt 28/28 sau sửa. Khi tự rà, cả sáu kiểm tra bổ sung về vai, điều kiện và ngôi kể ban đầu đều trượt. GREEN toàn bộ 34/34 và 1.076 kiểm thử liên quan. Giữ nguyên kiểm thử trước đó.
- Phát lại ngoại tuyến trên đầu ra đã lưu, không gọi mô hình. Lời tự làm của con ở cảnh 2 giữ đúng vai. A tiến tới bước cần đối chiếu lại bằng mô hình. B và phim chậu cây vẫn bị chặn khi sai thứ tự hoặc lẫn chỉ dẫn. Dựng thử 56 yêu cầu Writer trong 5 đợt, lớn nhất trong nhóm qua kiểm là 9.964 byte, dưới giới hạn 12.000 byte.
- Không thay điểm dừng, ngưỡng v1 hay cấu hình Gemini. Lượt phát lại không tính là nghiệm thu. Sau khi squash và triển khai, sinh lại từ sáu brief gốc trên staging với dữ liệu cách ly. Đối chiếu từng trace, đề xuất, bản áp dụng, kịch bản đã chọn và PDF để chấm riêng kỹ thuật, liền mạch và chất lượng.
- Checkout tạm không có dotenv hay DB thật. Chạy với `PYTHON_DOTENV_DISABLED=1`, SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2485, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`. Chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 bộ. Kiểm trình duyệt 320 px và 390 px đạt 48/48. Đã trả hai tệp Next tự sinh về bản gốc. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh. Giữ [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) nháp trong lúc chờ nghiệm thu.
