# Kiểm bản kịch bản đã chọn trước và sau khi in

Bước 10 của #353, sau #319. Một PR, `feat/review-screenplay-before-pdf` → `dev`, nền `5cbfe1f4215ead269c61b795b243ef78380c06a2`. Dự kiến 450–490 dòng kể cả bài kiểm và tài liệu.

1. Trước khi in, đọc lại đúng phiên bản đã chọn bằng API chỉ đọc. Đánh dấu cảnh, khối, câu có thể sai chữ, lặp động tác hoặc đặt lời không đúng lúc. Tách cảnh báo biên tập khỏi ràng buộc bắt buộc. Không viết lại, thêm thoại, đổi điểm dừng hay gọi mô hình.
2. Ước tính trên từng cảnh sau lọc, gồm hành động, lời và khoảng nghỉ ghi rõ. Tính một lần khi diễn đồng thời. Tách thời lượng mục tiêu, ước tính và số đo đọc diễn.
3. Sau khi in, đối chiếu nguồn Writer, lựa chọn, phiên bản, SHA-256, thứ tự từng khối, người nói, trang và nhịp kết. Kiểm riêng văn bản nguồn, ký tự font và chữ trích xuất. Không xác nhận ảnh khi chưa đủ bằng chứng.
4. Đọc phiếu v1 có dẫn chứng về mở–thân–kết, chuyển biến quan hệ, thoại hoặc khoảng lặng và nhịp kết. Dùng phiếu v1.1 riêng cho lựa chọn, hệ quả, thời gian và khác biệt từ brief. Không lấy chất lượng bù mốc trượt. Không ép ba cảnh.

Nghiệm thu bằng fixture cùng các hồ sơ đóng băng, tách từng đợt với mốc 08. Xác minh trace đã lưu và giữ kín hai ca cuối. Giữ mở #804 cho đợt sáu ca mới khi được chạy riêng theo #353 và đối chiếu ảnh theo #360. Không bật billing hoặc chờ đặt lại hạn mức.

## Cách đối chiếu

- Nền ban đầu là `4c3ff7957` sau #833. Đã đồng bộ #835 và #836, không đổi phần xử lý bản in. Chạy lại kiểm trên nền mới trước khi mở PR.
- Gọi `GET /api/projects/{project_id}/screenplay-selections/{selection_id}/print-review` trước khi xuất. Đối chiếu mã lựa chọn và phiên bản. `warnings` gợi ý đọc lại tại khối được chỉ ra. `violations` là lỗi bắt buộc. API không thay đổi lựa chọn hay quyết định xuất của tác giả.
- Từ `backend`, chạy `python -m scripts.print_review "$RUN" --audit "$AUDIT"` với thư mục bằng chứng v1 và phiếu v1.1 tương ứng. Bỏ `--audit` khi chỉ đọc v1. Giữ đầu ra trong vùng QA riêng vì có dẫn chứng gốc.
- Đối chiếu `mandatory` với phần kỹ thuật, liền mạch v1 và bản in. Tách riêng `quality` và `v1.1`. Chưa đủ bằng chứng thì không xác nhận đạt. Đọc thủ công để kiểm ngữ nghĩa, lỗi chính tả có từ hợp lệ và hình thức hiển thị.
