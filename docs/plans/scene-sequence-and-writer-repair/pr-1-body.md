Refs #679

## Nhận hành động trên từng vật và đếm theo ngữ cảnh

`fix/recognize-distributed-scene-actions` → `dev` · PR đầu tiên · Dự toán 300 + 45 = 345 dòng.

Tách bằng chứng người, động từ, vật và số đếm trong `author_sequence.py` và `scene_sequence.py`. Ghép các phần của cùng một thao tác khi có tập vật đã xác định và các phần không trùng nhau. Chặn việc suy số lượng từ âm thanh, danh từ chỉ dụng cụ hoặc câu kể. Đặt lại ngữ cảnh khi đổi người, vật hay cảnh.

## Kiểm chứng

- Nền thực tế và môi trường SQLite cách ly — `8442327d3bbe24c11b29050d88323c0e4ceaa68c`, checkout tạm, SQLite riêng, tắt dotenv và dùng provider giả.
- Đỏ dự kiến — Ca A mất hành động bấm vé. Ca C bị báo sai số lượng ngay cả khi có đủ hai vé và mốc sáng rõ.
- Xanh cần đạt — A và biến thể C đủ mốc qua kiểm tra. Một vé, sai chủ thể, làm lại, sai địa điểm hay câu phủ định vẫn bị chặn. Ca mở hộp và các mẫu cũ giữ kết quả.
- Lệnh kiểm trọng tâm từ `backend/`

```sh
PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q tests/test_distributed_scene_actions.py tests/test_author_action_sequence.py tests/test_outline_action_sequence.py tests/test_performed_action_order.py
```

- Bằng chứng trước và sau sửa, tên test và kết quả — `test_complete_distribution_is_one_action` và các đối chứng ban đầu có 10 lỗi, 156 đạt. Khi giữ “không gian”, thêm một ca đỏ vì nhận nhầm phủ định. Sau sửa, 168/168 đạt. Phát lại riêng A qua kiểm thứ tự, C còn thiếu mốc sáng.
- Suite backend, frontend và mobile 320/390 px theo [kế hoạch](plan.md) — Kiểm tra trọng tâm đạt. Backend đầy đủ dùng `python -B -m pytest -q` và job backend của Checks, chỉ squash khi xanh. Typecheck, lint, build, 47 frontend suites passed, 56/56 mobile screenplay browser tests passed.
- Số lần gọi provider giả, dữ liệu được giữ và kiểm tra hồi quy — Các test phân phối chỉ gọi hàm kiểm cục bộ, 0 lượt model. Giữ ca sai người, vật, thứ tự, phủ định, lặp vé và đổi bối cảnh.
- Kiểm diff, tổng dòng thêm và xóa thực tế, tối đa 499 — `git diff --check` đạt. Dự kiến theo numstat của bản đã stage 230 dòng.
- Rủi ro và cách hoàn tác — Có thể nhận nhầm thành hai vật khác nhau. Giới hạn theo chủ thể, số đếm và từ chỉ thứ tự. Hoàn tác PR này nếu vi phạm.
