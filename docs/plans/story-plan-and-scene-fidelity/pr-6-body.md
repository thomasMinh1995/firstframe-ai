# Khôi phục góp ý đã nhận khi tiến trình dừng trước lúc lưu

Refs #648

Fix · `fix/restore-validated-plan-reviews` → `dev` · Nền `f8eea02a7a707a4faec0056bbb23890e3f8b0a94` · Mã kiểm thử `2d0aca390594d7929fce2bd363bb5d1cee244eb5`.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 6 · +444 / −30 = 474 dòng.

## Thay đổi

- Nếu tiến trình dừng sau khi lưu phản hồi `evaluation` và trước khi ghi `plan_review_result`, lần tiếp tục do người dùng yêu cầu chỉ đọc lại dữ liệu đã nhận. Đối chiếu khóa yêu cầu, schema, đề cương, phiên bản nguồn và toàn bộ quy tắc Critic. Không có đường gửi ra mạng khi dữ liệu không khớp.
- Kiểm quyền xử lý, trạng thái và phiên bản ngay trong giao dịch ghi. Bảo toàn bản tác giả sửa, xử lý hủy và lượt thử lại sau 429/503. Kết quả không rõ, có lỗi hoặc trùng lặp không được xem là góp ý hợp lệ.
- Nhánh lỗi đã tái hiện độc lập với model. Bản ghi Flash MINIMAL cũ thiếu toàn văn phản hồi và ngoại lệ. Giữ #648 mở vì chưa đủ chứng cứ xác định nguyên nhân của riêng lượt đó.

## Bằng chứng

- **Đỏ** · `python -m pytest -q tests/test_recover_plan_review.py` trên `f8eea02` trượt 19/31 ca. Trong `test_valid_review_survives_interruption_once_on_its_original_plan`, chỉ ngắt sau khi nhận nhưng trước khi lưu mới làm mất góp ý. Đối chứng không ngắt và ngắt sau ghi đều đạt.
- **Xanh** · Đạt 31/31 ca mới và 777 ca liên quan. Kiểm tạo nháp, `/review`, `/review/stream` và `/plan/stream`, hai đường Gemini giả, khôi phục `passed=false` đúng một lần, kiểm lại trích dẫn, `unsafe_suggestion`, phiên bản, số lượt và xuất PDF.
- Thử bổ sung ngoại tuyến với đề bài “Hai tấm vé” và dữ liệu sinh giả. Ba ca ngắt trượt trước sửa. Sau sửa đạt 6/6 ca, gồm chặn hành động quá sớm, thiếu hành động và giữ PDF khi góp ý bị chặn.
- SQLite tạm, tắt dotenv, transport giả. Backend đạt 4.903 ca, bỏ qua 1 hợp đồng cũ, 7 cảnh báo Pydantic. Frontend đạt typecheck, lint, 47 bộ test, build, kiểm diff và 56/56 ca Chrome 320/390 px.
- Hoàn tác riêng PR này nếu cần, giữ chẩn đoán từ #649. Không thay schema lưu trữ, không gọi AI thật, không đổi billing, IAM, hạn mức hoặc cấu hình staging.
