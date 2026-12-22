Closes #679

## Kiểm mốc sáng và thứ tự trên toàn cảnh

`fix/verify-equivalent-scene-cues` → `dev` · Sau khi squash PR 1 · Dự toán 315 + 45 = 360 dòng.

Kiểm quan hệ thời gian giữa hành động cuối và mốc nhìn thấy trong `scene_sequence.py`. Đối chiếu cả `outline_cut_problem`, `_scene_order_error` và `validate_preview` trên toàn cảnh sau khi ghép khối. Kiểm cả tạo nháp, viết thử và chọn phiên bản. Ghi lại chính xác lỗi còn lại khi chỉ đủ một phần bằng chứng.

## Kiểm chứng

- Nền thực tế và môi trường SQLite cách ly — `3549973dfb9a6adcf6a65bfe312749d12458258b`, checkout tạm, SQLite riêng, tắt dotenv và dùng provider giả.
- Đỏ dự kiến — Ca B vẫn báo thiếu mốc dù có ánh sáng lên màn ảnh đúng lúc bố ngồi. Tách riêng biến thể chỉ sáng trên mặt để kiểm đối chứng.
- Xanh cần đạt — B và các biến thể đủ căn cứ đi tiếp, giữ nguyên câu chữ và nhịp diễn tới PDF. Cảnh sai mốc, đảo thứ tự hoặc chỉ sáng ở hành lang bị chặn. Ca C gốc được đánh giá độc lập về mốc kết.
- Lệnh kiểm trọng tâm từ `backend/`

```sh
PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q tests/test_equivalent_scene_cues.py tests/test_outline_action_sequence.py tests/test_writer_action_sequence.py tests/test_screenplay_selection.py tests/test_screenplay_pdf.py
```

- Bằng chứng trước và sau sửa, tên test và kết quả — `test_screen_is_illuminated`, đối chứng và luồng xuất có 9 ca đỏ ban đầu. Ba ca đảo thứ tự mệnh đề chỉ đồng thời cũng đỏ trước sửa. Sau sửa 121/121 đạt.
- Suite backend, frontend và mobile 320/390 px theo [kế hoạch](plan.md) — Kiểm tra trọng tâm đạt. Backend đầy đủ dùng `python -B -m pytest -q` và job backend của Checks, chỉ squash khi xanh. Typecheck, lint, build, 47 frontend suites passed, 56/56 mobile screenplay browser tests passed.
- Số lần gọi provider giả, dữ liệu được giữ và kiểm tra hồi quy — Hai phim mẫu A/B qua dàn cảnh và Writer đến PDF, mỗi cảnh gọi Writer giả đúng một lần. Phát lại văn bản A, B, D đạt tại bộ kiểm, C còn thiếu mốc màn ảnh.
- Kiểm diff, tổng dòng thêm và xóa thực tế, tối đa 499 — `git diff --check` đạt. Dự kiến theo numstat của bản đã stage 173 dòng.
- Rủi ro và cách hoàn tác — Kiểm nhầm ánh sáng ở vị trí khác hoặc lệch nhịp. Hoàn tác PR này để giữ riêng phần xử lý số lượng.
