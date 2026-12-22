# PR 9 · Chặn nguồn sai trước khi lưu khung

Closes #672

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/verify-plan-before-checkpoint` → `dev` · Sau khi squash PR 7, 8 · Dự toán +344 / −61 = 405 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `8442327d3bbe24c11b29050d88323c0e4ceaa68c`.

## Phạm vi và điều kiện nhận

**Cùng quy tắc trên luồng tay và nháp. Khung sai chưa thể cấp cho bước sau.**

- `backend/app/application/workflow.py`, `draft_workflow.py`, `backend/app/api/routes/projects.py` và `api/error_codes.py`, `api/schemas/draft_runs.py`.
- Kiểm cùng nguồn trong làm rõ và lập khung, kiểm toàn bộ mốc trước callback lưu. Nếu mâu thuẫn chắc chắn, trả mã hữu hạn và bước, chặn cấp nguồn cho Critic hoặc dàn cảnh. Tách trường hợp khung tốt và góp ý bị từ chối. Định nghĩa mã hữu hạn cho lỗi chặn và tín hiệu chưa chắc tùy chọn trên đầu ra công khai, kể cả mục con của nháp. Kiểm trạng thái sau GET. Không lưu văn bản hỏng thành bản có thể nhận. Giữ phản hồi trực tiếp, stream và trạng thái nháp nhất quán.
- **Quay lui** — Tắt V2 và đọc lại bản hợp lệ cuối. Không tự tạo checkpoint từ kết quả bị từ chối.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_intent_checkpoint.py tests/test_plan_content_checkpoint.py tests/test_plan_recovery.py tests/test_completed_critic_failures.py tests/test_draft_runs.py
```

- RED dự kiến — Provider giả trả đúng tiếng nhưng chốt quyết định ở giữa, phần kết lại nói còn mở. So với khung đúng có Critic lỗi. Tái hiện cả chờ làm rõ rồi tiếp tục, hủy và luồng checkpoint.
- GREEN cần đạt — Ca sai dừng trước on_planned, không gọi bước kế, không ghi đè bản cũ. Ca khung đúng còn nguyên bất kể Critic hỏng. Đọc được cả client cũ và mới. Không trả nguyên văn bị chặn. Ghi riêng bản thô và trạng thái lưu.
- Trên `8442327d3`, RED 31 ca thất bại, 137 qua. GREEN 168/168 qua. Kiểm riêng 168 biến thể VI/EN ở dạng NFC và NFD. Chặn 56/56 xung đột, giữ 56/56 bản hợp lệ (16 bản có cảnh báo), cảnh báo 56/56 trường hợp chưa rõ. Không có lần gửi thật.
- Đã chạy mục 5 của [kế hoạch](plan.md) với SQLite, dataset và provider giả cách ly, dotenv tắt. Toàn backend 5.371 qua, 1 bỏ qua, 7 cảnh báo. Frontend qua typecheck, lint, 47 suite, build và diff. Browser qua 320/390/1440 px, bàn phím, focus, lưu chậm, tách ngôn ngữ và tắt bộ chọn.
- Diff +428 / −21 = 449 dòng tính cả mẫu này. Đối chiếu lại trên GitHub trước squash.
- SHA nhánh, review, CI và kết quả squash được ghi ở PR và bảng theo dõi sau khi GitHub cấp mã.
