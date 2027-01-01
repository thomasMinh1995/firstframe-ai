Refs #1007

## P0 · PR 08

- Cho góp ý trực tiếp trên khung viết dở, giữ số thẻ và chỉ dùng trích dẫn có chữ.
- Hướng dẫn làm rõ riêng khi muốn phương án khác. Kiểm đúng nguồn đã lưu, giữ đề xuất tách khỏi bản đang viết kể cả khi Critic lỗi.
- Nhánh `feat/optional-ai-on-manual-plan` vào `dev` từ `4323b273fcd8b3afd11291ba06ba1a52b143934b`. Dự toán 350 dòng.
- PR độc lập. Kiểm bằng khung đã lưu qua API. Giữ issue mở để đối chiếu với PR 03, 05 và luồng tạo khung khi tích hợp. Không merge.

## Kiểm thử

Trước và sau sửa, chạy `python -m pytest tests/test_projects.py -k manual_partial` và `pnpm test` trong từng thư mục tương ứng. Trước sửa có thể lấy thẻ rỗng làm nguồn và nhận sai bản cuối. Sau sửa phải loại bỏ các trường hợp đó. Kiểm thêm typecheck, lint, build và trình duyệt với provider giả.
