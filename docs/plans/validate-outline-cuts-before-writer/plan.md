# Kiểm điểm dừng trước Writer (#329)

Nhánh `fix/validate-outline-cuts-before-writer` từ `dev` tại `bad5fbf98ec83e06d3bb4aae46ee10dad2bb6213`. #328 đã squash qua PR #331 sau 4/4 CI. Dự toán 300 dòng thêm và xóa. #330 phụ thuộc cổng này.

- Tách nhịp kết hành động hoặc âm thanh từ yêu cầu tác giả đã lưu. Kiểm bản đề xuất và kiểm lại snapshot lúc mở Writer qua API hoặc khi tiếp tục tạo bản nháp tự động.
- Đọc bằng chứng đúng cảnh, kể cả dấu trích dẫn bao ngoài và trường chuyển cảnh. Giữ prompt nguồn, ngôn ngữ và các nhịp đúng khi yêu cầu sinh lại.
- Chạy `python -m pytest -q tests/test_outline_cut_handoff.py tests/test_draft_runs.py` theo thứ tự đỏ rồi xanh. Kiểm backend, chuỗi frontend và trình duyệt 320/390 px qua SQLite tạm. Đối chiếu diff và CI trên đúng SHA trước khi squash.

## Kết quả ở checkout cách ly

- RED trên `bad5fbf9`. Endpoint trả 200 dù có ánh nhìn sau lần chạm sách. Reviewer cũng bác nhầm nhịp hai người cùng buông tay.
- GREEN với cùng kỳ vọng. Endpoint trả 422 khi vượt mốc, nhận bản kết đúng, nhận dẫn chứng có dấu trích dẫn và nhận nhịp hai người cùng buông tay. Hồi quy riêng xác minh tiếp tục từ checkpoint dàn cảnh lỗi cũng chưa gọi Writer.
- Chạy backend, typecheck, lint, test, build và 48 lượt trình duyệt ở 320/390 px với SQLite tạm. Lượt thăm dò bằng Ollama xác nhận cổng trả 422 cho ca A khi cả ba mốc chưa được giữ. Issue #330 xử lý cách sinh lại và nghiệm thu A/B.
