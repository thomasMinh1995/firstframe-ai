Refs #356
Refs #353

## Khôi phục nguồn thứ hai khi Gemini ghi nhãn cạnh câu trích

Nhánh `fix/critic-quoted-sources` vào dev từ `cb77229ff624d411cc32b0316650a6020bf9ba59`.

Ở ca 02, Critic dẫn hai câu trong nhận xét nhưng trả `related_source=none`. Cùng quyết định có ba thẻ hỗ trợ. Bộ kiểm tra chỉ thấy nguồn chính nên chặn câu trích còn lại với `invalid_quote`.

## Cách đối chiếu

- Giữ nguồn chính từ `draft_quote`. Chỉ bổ sung liên kết khi nhận xét và quyết định cùng báo `mismatch`, hai nhãn nằm ngoài lời trích trong lý do và trùng với hai nhãn cạnh câu trích trong nhận xét.
- Mỗi câu trích phải xuất hiện nguyên văn trên duy nhất một thẻ tường thuật, khớp nhãn hiển thị. Hai thẻ phải khác nhau, trong phạm vi đang xét và cùng thuộc quyết định đó. Thứ tự của danh sách hỗ trợ không quyết định đích sửa.
- Diễn đạt vị trí theo thứ tự bản thảo trong bản hiển thị. Giữ nguyên câu trích, đề xuất, bản ghi Gemini, điều kiện xuất bản, câu hỏi còn mở và điểm cắt. Không bổ sung nguồn nếu đã có liên kết hoặc bằng chứng mơ hồ.

## Kiểm chứng ngoại tuyến

- Từ backend, chạy `python -m pytest -q tests/test_critic_quoted_sources.py tests/test_gemini_feedback_references.py` trên nền có bổ sung kiểm thử rồi trên bản sửa. Trước sửa 6 trượt, 46 đạt. Sau sửa 52/52 đạt, gồm khôi phục sau gián đoạn bằng phản hồi có sẵn với Gemini Developer và Vertex giả lập.
- Phát lại ca 02 của cb77229f với khóa yêu cầu khớp, chặn mạng và cách ly SQLite. Trước sửa, phản hồi gốc và bản ghi chuẩn hóa đều bị chặn ở bước kiểm câu trích. Sau sửa, cả hai cho cùng hai đích, đúng thứ tự, đúng nguyên văn. Bản lưu 0029bc3e cũng đạt trên cả hai đường phát lại.
- Toàn backend với `python -m pytest -q -rs -n 4 --dist loadfile` đạt 11.538 kiểm thử, bỏ qua một kiểm thử dành cho phiên bản lịch sử, 7 cảnh báo.
- Frontend đạt typecheck, lint, test và build. Mobile lần đầu đạt 56/62 khi chạy đồng thời với backend. Chạy lại riêng trên localhost đạt 62/62 ở 320 và 390 px, giữ nguyên timeout. Ruff còn 21 cảnh báo trùng mã nền trong các tệp đã kiểm.
- Không đổi prompt hay schema, không gọi Gemini. Cần nghiệm thu lại trên staging khi được giao. Giữ #356 và #353 mở.
