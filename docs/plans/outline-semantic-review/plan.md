# PR 2 · Rà từng yêu cầu của dàn cảnh

Refs #801. Nhánh `fix/outline-semantic-review` → dev, nền `c79c96c5d947787a2057b9299d25d79335f57230` sau squash #955.
Dự toán 340–480 dòng. Dừng sau PR 2. Không triển khai thay đổi quyền chặn hay bàn giao sang Writer của PR 3.

- Khi tắt, giữ nguyên config checkpoint, prompt, schema và điều kiện gọi hiện tại.
- Khi thử bằng provider giả, thay đúng một lượt outline_cut_review bằng danh sách yêu cầu có mã.
- Kiểm đủ ID, cảnh, trường, câu hiện có, phạm vi kiểm và kết luận. Bản chưa rõ hoặc sai hợp đồng không được tự sửa hay sang Writer.
- Gộp vi phạm đã xác minh trong một lần sửa. Giữ cảnh đạt cùng nhịp nối. Kiểm lại bản ghép.
- RED rồi GREEN từ backend sạch bằng `PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_semantic_outline_review.py`.
  Nền chưa ghi policy khi thử bật và vẫn yêu cầu schema một lỗi. Kiểm thêm replay, 503, ngân sách, nguồn và PDF.
- Chạy lại bộ phát triển đã khóa của PR 1. Không sử dụng holdout để xây prompt. Không gọi dịch vụ thật.
- Dừng khi có tác động mặc định, gửi trùng, bỏ lọt lỗi đã xác minh hoặc thay đổi bản tác giả. Khôi phục cờ tắt,
  giữ các checkpoint khác cấu hình, xác nhận không tái gửi và mở lại được bản đã lưu.

## Phạm vi thử và nghiệm thu

Với lô chuẩn #353, [xác minh trực tiếp hai cờ backend](../verify-story-to-pdf-p0/next-p0.md#g0-backend-flags). Thiếu trường `outline_semantic_review` khi bộ rà soát không dùng Gemini chưa chứng minh cờ tắt.

Chỉ khi FIRSTFRAME_OUTLINE_SEMANTIC_REVIEW=true và reviewer mang metadata Gemini mới ghi
policy vào cấu hình lượt mới. Không đặt cờ trong môi trường dùng chung. Tắt bằng cách bỏ biến.
Giữ đường chuyên biệt cho tham chiếu vật và các chốt cục bộ. Mã R áp dụng cho từng cặp
cảnh và yêu cầu duy nhất trong đầu vào review đã có, chỉ có hiệu lực trong yêu cầu đó.
Kiểm tra nguồn xác nhận câu tồn tại đúng chỗ. Độ chính xác khi hiểu nghĩa, phát hiện thiếu,
chi phí và độ trễ thực tế cần nghiệm thu riêng trước khi cân nhắc bật.

- RED trên nền ở so sánh cấu hình, GREEN 20 test giả lập gồm 503, đổi prompt và lỗi bằng chứng.
- Từ backend chạy python -m scripts.outline_diagnostics. 30 ca trùng baseline đã khóa từng byte.
  Replay cục bộ 10 bản cũ vẫn chặn 7, còn 1 chẩn đoán chung và nhận diện 2 lỗi hướng.
  Hai phép đo này kiểm hồi quy xử lý cục bộ, không chấm khả năng hiểu nghĩa của AI.
