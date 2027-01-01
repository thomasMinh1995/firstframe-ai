Refs #974

## Khôi phục trực tiếp sau khi thay dàn cảnh

Khi chỉ còn các bản lịch sử, tác giả có thể vào Đọc & xuất, chọn đúng bản và mở cùng ID trong Bản đã lưu. Có thể tải PDF trước khi khôi phục. Nếu bản đó đã được chọn để xuất, giao diện dùng lại PDF tương ứng.

- Khôi phục nguyên kịch bản và nguồn đã chọn. Số phiên bản mới bằng phiên bản lớn nhất cộng một. Giữ kiểm tra chủ dự án, revision và ID. Khi có bản hiện hành, vẫn lưu lịch sử trước khi thay.
- Nếu mất phản hồi, chỉ đọc lại. Đối chiếu dự án, revision, bản lịch sử, kịch bản, nguồn, khung, dàn cảnh và lựa chọn PDF. Không tự gửi POST lần hai.
- Giữ chặn Writer khi thời lượng không khớp. Cho tự sửa, lưu, xuất và chủ động yêu cầu góp ý dựa trên kịch bản được khôi phục.

Nhánh `fix/restore-archived-screenplay` từ `dev` tại `146e3293031dd78c05991705880580402e525421`. Kiểm độc lập trước khi tích hợp PR 05. Giữ issue mở để đối chiếu trên nhánh chung.

## Kiểm tra

- Đỏ tại `0980d0ec` trước cập nhật tài liệu #970. Ca `test_restore_without_current_after_replan` trả 404 dù ID đúng. Ca `archived-screenplay.cjs` cho thấy Đọc & xuất bị khóa.
- Từ backend trong môi trường tạm, chạy `python -m pytest -q tests/test_duration_handoff.py tests/test_screenplay_review.py tests/test_screenplay_selection.py tests/test_screenplay_pdf.py tests/test_screenplays.py tests/test_authentication.py`. Dùng SQLite tạm và provider giả.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Dùng fixture `ui_workspace_fixture.py` cho `pnpm test:browser:screenplay-mobile`. Kiểm cả nhấn phím, tải lại PDF và phản hồi 503 sau khi máy chủ đã ghi.
- Khi sai phiên bản hay nguồn, ngừng khôi phục và kiểm lịch sử, nội dung, PDF trên bản sao với mã trước PR. Không cần migration.
