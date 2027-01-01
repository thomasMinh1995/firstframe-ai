# P0 · PR 04 · Cảnh báo khi tự viết

[Issue #965](https://github.com/thomasMinh1995/firstframe-ai/issues/965) · `fix/manual-writing-warnings` → `dev` · `599ff3cbc2a9bf249f3ff7f35b679e2cdf0f148a`. Dự toán 260–440 dòng. [Thân PR](pr-4-body.md) dùng Refs để theo dõi nghiệm thu giao diện trong PR 05.

PR độc lập với #954, #958 và #963. Dùng API đang có trên dev để tạo dự án từ Chất liệu. Không đổi cấu trúc cơ sở dữ liệu. Chỉ dự án có bản vượt cảnh báo mới lưu thêm ID kịch bản. Chỉ POST /screenplay nhận xác nhận thủ công.

1. Từ backend chạy `python -m pytest -q tests/test_manual_writing_warnings.py`. Trước sửa, dự kiến 422 chưa có mã cảnh báo và dữ liệu xác nhận. Sau sửa, M07 và M08 trả 422 kèm phạm vi cần duyệt, rồi mở đúng các cảnh đã lưu sau khi xác nhận.
2. Phân loại ngay tại kiểm tra số cảnh và điểm cắt. Giữ thông báo cũ cho bên gọi nghiêm ngặt. Cảnh báo đầu không được che lỗi bắt buộc ở cảnh sau. Chỉ cho xác nhận đúng revision, ID, phiên bản dàn cảnh và tập cảnh báo.
3. Kiểm tra nguồn, thời lượng, chữ hỏng, thiếu trường, mã khác, Writer, đường tự động, chọn PDF và thử lại cùng request_id. Chạy toàn bộ backend với SQLite tạm và provider giả. Đối chiếu thêm hợp đồng #954 trên bản sao.
4. Dừng khi mất chữ, thay nhầm phiên bản, chấp nhận xác nhận cũ hoặc gọi AI ngoài ý muốn. Nếu phải quay lui, tạm ngừng Writer cho dự án có cảnh báo, giữ bản sao và kiểm lại nội dung cùng lịch sử. Mã cũ bỏ qua trường ID mới và có thể làm mất dấu này khi lưu lại. PR 05 phụ trách giao diện và nhắc xuất sớm.

### Hồi quy Writer

CI trên `4819fa14` phát hiện 18 ca lỗi khi kiểm tra lại mọi kịch bản cũ. Chạy `python -m pytest -q tests/test_bilingual_screenplay_writer.py tests/test_short_film_ending.py tests/test_writer_scene_budget.py tests/test_manual_writing_warnings.py`. Chỉ kiểm bổ sung trước Writer cho các ID đã xác nhận. Giữ dấu qua sửa và khôi phục, không cho PUT thay danh sách này, không đưa vào dataset. Kiểm đọc lại bằng schema của dev trên dữ liệu mẫu.
