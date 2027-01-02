Refs #1000

## Từ một cảnh đã viết đến bản có thêm cảnh cuối

- PR 07a, nhánh `feat/append-screenplay-scenes` tách từ `dev` ở `bb5d62935ae701f967caa4498bc0a30da183e35f`. Dự toán 390 dòng. Kiểm API độc lập theo mục 3C, M09 và M10. Giữ issue để nghiệm thu cùng PR 04, 07 và giao diện PR 07b.
- Mở rộng `POST /api/projects/{id}/screenplay`. Giá trị `mode="append"` yêu cầu `revision`, `request_id`, `screenplay_id`, `screenplay_version`, `outline_id` và `outline_version`. Giữ nguyên lệnh mở bản trắng cũ. Từ chối nội dung kịch bản gửi kèm.
- Kiểm nguồn đóng băng, giới hạn phim ngắn và thứ tự cảnh. Lưu lịch sử cùng bản mới trong một lần ghi. Gửi lại đúng yêu cầu chỉ đọc kết quả, kể cả khi đã chuyển sang bản khác. Không kích hoạt AI.
- Dùng kiểm tra thời lượng và điểm cắt chung trên dev. Khi tích hợp PR 04, cả hai chế độ phải qua cùng xác nhận cảnh báo. Không bỏ qua kiểm tra trong lúc chờ tích hợp.

## Kiểm thử và khôi phục

Chạy `python -m pytest -q tests/test_append_screenplay.py` với SQLite tạm và provider giả. Trước thay đổi, yêu cầu nối hợp lệ phải bị từ chối vì chưa có hợp đồng. Sau thay đổi kiểm tiêu đề, thoại, ID, nguồn gốc, PDF cũ, cảnh trùng tên, thử lại, dữ liệu sai và xung đột. Chạy thêm các bộ kịch bản và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm di động với fixture QA.

Nếu mất chữ, sai liên kết hoặc nhân đôi bản, ngừng gửi lệnh nối. Quay về mã cũ, đối chiếu lịch sử và PDF trên bản sao trước khi khôi phục bản người viết chọn. Không thay đổi định dạng lưu trữ.
