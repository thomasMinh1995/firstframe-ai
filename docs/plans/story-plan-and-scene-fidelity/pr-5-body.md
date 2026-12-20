# Giữ hành động qua Writer, bản đã lưu và PDF

Refs #297

Fix · `fix/verify-screenplay-action-sequence` → `dev` · Nền `180e7a345d064386044fe6e8e582dfb8c5144783` · Mã kiểm thử `45efd4468da33f955ddd5669f32494d950b7883b`.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 5 · +314 / −17 = 331 dòng.

## Thay đổi

- Writer nhận đoạn nguồn của cảnh đích trước khi đo ngân sách ngữ cảnh, kể cả khi rút gọn. Tăng phiên bản chỉ dẫn lên `screenplay-scene-v50-author-order` để nhận ra checkpoint khác cấu hình.
- Đối chiếu tiêu đề và các khối hành động với dàn cảnh đã chọn khi nhận kết quả, xem trước và áp dụng. Sửa một số khối thì kiểm trên cảnh đã ghép. Lời thoại không thay được hành động. Tác giả vẫn có thể sửa văn bản thủ công.
- Giữ cảnh đã hoàn tất khi tạo nháp bị ngắt. Kiểm bản đã chọn qua lưu, tải lại và trích văn bản trong PDF theo từng tiêu đề. Sửa bản đang viết không thay PDF cũ.

## Bằng chứng

- **Đỏ** · `python -m pytest -q tests/test_writer_action_sequence.py` trên `180e7a3` trượt 20/24 ca, gồm `test_writer_refuses_to_move_erase_duplicate_or_say_the_action`. Trên `2ed9cc5` thêm hai ca cho qua tiêu đề sai địa điểm.
- **Xanh** · 26/26 ca mới và 1.218 ca liên quan đạt. Có ca mở hộp, hai vị trí dừng khi tạo nháp, hai phim gia đình trong bộ hồi quy, thoại, điểm cắt, thời lượng và PDF. Xác nhận số lượt gửi bằng provider giả với SQLite tạm và tắt dotenv.
- Đọc lại ba kịch bản cũ qua `validate_preview` ngoại tuyến. Flash-Lite và bản kết hợp bấm ở quầy, thiếu hành động trong khán phòng. Bản Flash MINIMAL đúng thứ tự ở kịch bản cuối.
- Backend đạt 4.872 ca, bỏ qua 1 hợp đồng cũ, 7 cảnh báo Pydantic. Frontend đạt typecheck, lint, 47 bộ test, build, kiểm diff và 56/56 ca Chrome ở 320/390 px.
- Giữ #297 mở cho phần nghiệm thu phim gia đình, diễn thử thời lượng và PDF kèm ảnh. Hoàn tác PR này trước PR 4. Không gọi AI thật, đổi billing, IAM, hạn mức hay cấu hình staging.
