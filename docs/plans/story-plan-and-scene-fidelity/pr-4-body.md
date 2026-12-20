# Kiểm tra mốc hành động trước khi mở Writer

Refs #297

Fix · `fix/check-action-sequence-before-writing` → `dev` · Nền `08fe7064a3404ae09d4359e79d5a8115e66f381a` · Mã kiểm thử `96f70bcc06844ba8e33cf5896bd80efe0d8b5a71`.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 4 · +433 / −18 = 451 dòng.

## Thay đổi

- Kiểm địa điểm, người, số lượng, thứ tự vào cảnh, hành động và mốc kết rõ ràng trên nguồn tác giả. Phân biệt việc thực hiện với dự định, phủ định, lời kể, trích lời và việc cầm dụng cụ.
- Kiểm dữ liệu gốc, bản sau xử lý và chuyển cảnh. Giữ lại cảnh đúng trong lượt sửa sẵn có. Dùng chung quy tắc khi sửa một cảnh, mở Writer thủ công và tiếp tục từ checkpoint có hoặc chưa có khung kịch bản.
- Không gửi thêm yêu cầu, tự sửa bản đã lưu hoặc bắt từng câu tiếng Anh phải chứa động từ tiếng Việt. Đối chiếu thứ tự bằng các mẫu tiếng Việt có căn cứ. Cách diễn đạt khác vẫn cần tác giả duyệt.

## Bằng chứng

- **Đỏ** · `python -m pytest -q tests/test_outline_action_sequence.py` ở `08fe706` trượt 32 ca, gồm `test_resume_revalidates_the_checkpoint_before_any_writer_request` và ca hành động xảy ra sớm ở quầy.
- **Xanh** · 660 ca liên quan đạt, gồm lỗi cũ ở `test_transition_cannot_complete_next_action`. Kiểm giữ dự án, cảnh chưa sửa, số lần gửi và cấm gọi Writer khi mốc sai. Phát lại ba dàn cảnh cũ ngoại tuyến, tách riêng kết quả kịch bản cuối.
- SQLite tạm, tắt dotenv và dùng provider giả. Backend đạt 4.846 ca, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo Pydantic. Frontend đạt typecheck, lint, 47 bộ test, build, kiểm diff và 56/56 ca Chrome ở 320/390 px.
- Bước tiếp theo kiểm nội dung sau Writer, phiên bản được chọn và PDF. Giữ #297 mở. Hoàn tác PR 5 trước PR này nếu cần. Chưa chạy AI thật. Không đổi billing, IAM, hạn mức hoặc cấu hình staging.
