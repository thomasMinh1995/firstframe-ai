# Giữ phần việc của mỗi người trước khi nói tới kết quả

Refs #725

Nhánh `fix/keep-shared-actions-before-result-dialogue` vào `dev`, nền `d6a22cfb620a632cf7c5262dad5a966c5a09cc13`. Độc lập. Nhận phần việc chung từ #729, kiểm câu xác nhận kết quả từ #772 và toàn bộ bài kiểm tương ứng. Dự toán tối đa 499 dòng, gồm [mẫu PR](pr-1-body.md).

1. Khi Story Plan đã chốt người giữ và vật cần giữ trong lúc người khác làm, kiểm đúng chủ thể và thời điểm. Chỉ phục hồi hỗ trợ vào hành động rõ ràng. Chặn cảnh có mâu thuẫn, không ghi đè cảnh khác hoặc suy diễn hành động đã bị tác giả cấm.
2. Giữ thành quả sau thử, chỉ nhận lời khẳng định có căn cứ. Giữ riêng câu hỏi, lời dự đoán, cử chỉ và câu gốc. Kiểm cách tả mở đầu và hướng dịch chuyển có chứng cứ cụ thể. Bảo toàn thứ tự trước mốc cuối.
3. Từ backend cách ly với SQLite tạm, tắt dotenv. Chạy `python -B -m pytest -p no:cacheprovider -q tests/test_continuous_support.py tests/test_result_dialogue_order.py tests/test_required_work.py`. Kiểm đỏ trên dev và ứng viên trước sửa cho phần mới, xanh trên nhánh. Đối chứng đổi vai, sai vật, phủ định, lặp, thiếu thao tác, sai đích. Kiểm cả tổ hợp, backend đầy đủ, frontend, mobile 320/390 và CI đúng SHA.
4. Phát lại đầu vào cố định và sinh sáu nháp staging cách ly bằng Gemini Developer, billing tắt, tối đa 96 lần gửi, dự kiến 40–60 lần và 150–220 nghìn token trong 10–20 phút. Chấm từng bước theo metric v1, đối chiếu Langfuse, kiểm thứ tự, thời lượng, lời lặp và điểm dừng trên bản in. Chưa có PDF thì báo chưa xác minh. Không góp ý tay, không sửa prompt, không công khai dữ liệu hai ca cuối. Giữ nháp cho tới khi được phép merge.
