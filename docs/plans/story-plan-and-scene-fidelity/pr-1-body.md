# Giữ nguyên nhân khi góp ý đề cương bị gián đoạn

Refs #648

Fix · `fix/plan-review-failure-causes` → `dev` · Nền `941dd6397287283cbe9f87c42043568760fbc878` · Mã kiểm thử `81bb702ac3847af7b2dffc087a13474592ceca15`.
Kế hoạch `docs/plans/story-plan-and-scene-fidelity/plan.md` · PR 1 · +415 / −11 = 426 dòng.

## Thay đổi

- Lưu mã nguyên nhân, bước xảy ra lỗi và phiên bản nháp trong `plan_review_failure` riêng của lượt chạy. Giữ chẩn đoán khi rà cảnh có lỗi sau đó, xóa khi tiếp tục thành công sau 429 hoặc 503.
- Không chuyển trường nội bộ hoặc thông báo thô của Critic ra API. Giữ thông báo cho bản cũ, cách xử lý `unsafe_suggestion`, hủy, sai ngôn ngữ và kết quả chưa rõ. Không tự gọi lại AI.
- Kèm kế hoạch, dữ liệu giả tái hiện ba vấn đề và mẫu mô tả từng PR. Phần này chưa sửa các nhận xét về số cảnh hay thứ tự hành động.

## Bằng chứng

- **Đỏ** · `python -m pytest -q tests/test_plan_review_diagnostics.py` ở `941dd63` trượt 10/10 vì thiếu nguyên nhân riêng. Cùng lỗi khi phản hồi bị từ chối và khi mô phỏng lỗi ghi SQLite.
- **Xanh** · 234 kiểm tra liên quan đạt, gồm 10 ca trên. Kiểm ghi, tải lại, mã ngoài danh sách cho phép, số lần gửi và cảnh báo của cảnh sau. Thêm đối chứng tiếp tục sau 429/503 trong bộ đầy đủ.
- SQLite tạm, dotenv tắt và provider giả. `python -m pytest -q` đạt 4.724 ca, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo tuần tự hóa Pydantic. Frontend đạt typecheck, lint, 47 bộ kiểm, build, kiểm diff và 56/56 ca mobile trên Chrome ở 320/390 px.
- Đã tách một trường hợp mất góp ý khi dừng sau khi nhận phản hồi và trước khi lưu kết quả. Xử lý tại PR 6. Chưa đủ dữ liệu để kết luận nguyên nhân lịch sử trên Flash MINIMAL. Giữ #648 mở.
- Có thể hoàn tác riêng PR này. Không thay billing, IAM, cấu hình staging hoặc model mặc định.
