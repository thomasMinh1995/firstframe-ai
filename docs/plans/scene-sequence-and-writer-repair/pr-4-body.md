Closes #680
Refs #679

## Tự sửa một lần trong nháp và khôi phục an toàn

`fix/recover-rejected-draft-scene-once` → `dev` · Sau khi squash PR 3 · Dự toán 370 + 50 = 420 dòng.

Trong `draft_workflow.py`, bắt riêng lỗi PR 3 tại vòng viết cảnh. Dùng lại `RecordedProvider`, cơ chế hủy, giới hạn và checkpoint hiện có. Kiểm toàn bộ phản hồi sửa như lần đầu. Chỉ ghi bản đạt vào nháp. Đối chiếu bản lưu, phiên bản chọn và PDF. Giữ nguyên API viết thử, sửa khối, xử lý lỗi mạng và luồng chấp nhận bản nháp.

## Kiểm chứng

- Nền thực tế và môi trường SQLite cách ly — `d8ca791cd1a932d70e3b8c6b17357df3e93b4cd0`, checkout tạm, SQLite riêng, tắt dotenv và dùng provider giả.
- Đỏ dự kiến — Provider giả trả cảnh sai rồi đúng nhưng nháp dừng ở 1/2. Tiếp tục cùng yêu cầu chỉ phát lại bản sai.
- Xanh cần đạt — Nháp tự sửa đúng cảnh, duyệt 2/2 và xuất đúng bản. Sau hai kết quả sai, nháp dừng có kiểm soát. Không tạo thêm lượt khi tiếp tục, khởi động lại hoặc gặp trạng thái chưa rõ.
- Lệnh kiểm trọng tâm từ `backend/`

```sh
PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q tests/test_draft_writer_repair.py tests/test_draft_runs.py tests/test_draft_progress.py tests/test_provider_checkpoint_recovery.py tests/test_draft_unavailable.py tests/test_staging_gemini.py tests/test_screenplay_pdf.py
```

- Bằng chứng trước và sau sửa, tên test và kết quả — `test_automatic_correction_preserves_first_scene_and_selected_pdf` tái hiện partial. Ban đầu 12 ca đỏ, 7 đạt. Sau sửa 173 kiểm thử trọng tâm đạt. Bổ sung ca hai cảnh cần sửa riêng và bản ghi cũ thiếu định danh, kiểm lại 47 ca tích hợp cùng `test_writer_action_sequence.py`, tất cả đạt.
- Suite backend, frontend và mobile 320/390 px theo [kế hoạch](plan.md) — Kiểm tra trọng tâm đạt. Backend đầy đủ dùng `python -B -m pytest -q` và job backend của Checks, chỉ squash khi xanh. Typecheck, lint, build, 47 frontend suites passed, 56/56 mobile screenplay browser tests passed.
- Số lần gọi provider giả, dữ liệu được giữ và kiểm tra hồi quy — Lần đầu hợp lệ dùng 1 lượt Writer cho cảnh. Khi cần sửa dùng tối đa 2 lượt. Kiểm tiếp tục đồng thời, ngắt, nguồn đổi, hủy, 429, 503, timeout và sai cấu trúc. Ca cũ giữ nguyên kỳ vọng dừng khi hết ngân sách bằng cách đặt hạn mức tường minh. Bản chọn và PDF không lẫn cảnh sai.
- Kiểm diff, tổng dòng thêm và xóa thực tế, tối đa 499 — `git diff --check` đạt. Dự kiến theo numstat của bản đã stage 303 dòng.
- Rủi ro và cách hoàn tác — Nếu có gửi trùng, hoàn tác PR này. Giữ các biên nhận đã ghi và không tự gửi lại khi chưa rõ kết quả.
