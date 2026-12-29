# Giữ cảnh đã viết khi dịch vụ từ chối lượt sửa

PR 1 · Refs #353 · `fix/writer-repair-resume` → `dev` từ `3570930ca2372bf286c8740aa8724f9ede331c30`. Dự kiến dưới 110 dòng. Chờ nghiệm thu sáu ca sau merge.

- GET và POST dùng chung điều kiện tiếp tục. Với 503 hoặc 429 đã xác nhận ở lượt sửa duy nhất của cảnh đang viết, giải thích lý do dừng, giữ cảnh trước và revision. POST trả 409. Từ chối lượt viết thường vẫn cho nối, kết quả chưa rõ vẫn dừng.
- Dùng thông báo có sẵn của DraftRunPanel, tiếng Việt và Anh. Kiểm bằng cảnh quầy vé và khán phòng trong fixture Writer. Giữ nguyên prompt, giới hạn, lưu trữ và giao diện đọc bản nháp.
- Kiểm đỏ rồi xanh bằng `python -m pytest -q tests/test_draft_writer_repair.py -k confirmed_writer` và `pnpm test`. Trước sửa có thể tiếp tục sai, sau sửa không hiện hành động thử lại và không gửi thêm. Chạy suite backend liên quan, typecheck, lint, test, build và mobile 320/390 trong checkout sạch, SQLite tạm, provider giả.
- Bộ QA riêng ngoài repo phải dừng trước retry khi cùng mã lỗi lặp trong lô. Tách lỗi 503 của góp ý cuối nếu đã xác minh kịch bản, PDF, nguồn và trace. Giữ lỗi trong báo cáo. Kiểm mô phỏng trước khi chốt lại SHA sau merge. Không chạy staging trong bước này.
- Dừng nếu mất cảnh, đổi revision khi bị chặn hay chặn nhầm lần viết thường. Nếu cần, hoàn tác thay đổi bằng PR và kiểm lại dữ liệu đã lưu cùng các ca trên. Không phát lại yêu cầu cũ.
