# PR 5 · Cô lập cấu hình thử và đo nền B0

Closes #639

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`feat/qwen-writing-profile` → `dev` · Sau khi squash PR 2–4 · Dự toán +303 / −46 = 349 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền triển khai `53e42fe2f6f5c886173145ecf4685c13f265cec0`.

## Phạm vi và điều kiện nhận

**Tắt thử cho kết quả cũ, đổi cấu hình giữa chừng không gửi lại. Đo nền hai model.**

- Mới `backend/app/application/writing_profile.py`, `draft_workflow.configuration`, `workflow.create_story_generation_service` và cấu hình lệnh đo.
- Chỉ bật V2 với cờ thử song ngữ, Ollama local và model cho phép. Chọn cấu hình một lần cho cả lệnh. Ghi phiên bản hợp đồng, prompt và quy tắc mới vào cấu hình có hiệu lực. Thêm lựa chọn CLI hồ sơ V1/V2 trong môi trường sạch của lệnh đo. Băm ổn định khi V2 tắt. Băm riêng chính sách Qwen V2 theo cách #634 xử lý `gemini_plan_review`, không đổi khóa hoặc dữ liệu Gemini. Giữ provider khác, cờ UI và triển khai nguyên vẹn.
- **Quay lui** — Tắt V2, khởi động lại backend thử, đọc lại checkpoint. Không thay băm cũ hay tự phát lại yêu cầu.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_qwen_writing_profile.py tests/test_draft_writing_target.py tests/test_writing_language_recovery.py tests/test_provider_checkpoint_recovery.py
```

- RED dự kiến — Đổi cấu hình sau checkpoint nhưng trước tiếp tục, hoặc yêu cầu V2 khi cờ cha tắt. So byte ở V1 với nền cho cùng fixture.
- GREEN cần đạt — Cả bốn tổ hợp cờ đúng. Khi cấu hình đổi, lượt đang dở dừng với configuration_changed trước khi gửi. Không có cuộc gọi thêm. Sau squash, đóng băng công cụ rồi đo B0 mới trên V1 của cả hai model, 96 lượt riêng. Giữ kín K.
- RED trên `53e42fe` — 14 ca mới trượt, 89 qua, gồm 6 ca V2 không áp dụng. GREEN cùng lệnh — 103/103 qua. Bổ sung thay schema, thông tin model hỏng hoặc không có, lỗi chọn V2 và phát lại sai chính sách — 109/109 qua.
- Bốn mã băm cấu hình V1 khớp nền. Kiểm 10 hành trình mô phỏng trên hai model với đồng hồ giả cố định. 120/129 yêu cầu HTTP khớp nguyên trạng, cả 129 khớp khi chuẩn hóa UUID tự sinh. Giữ cách chọn thoại #629. Phát lại riêng 32 bộ phản hồi lịch sử qua HTTP giả, ghi 332 lần gửi mô phỏng, không tính điểm.
- Cờ `FIRSTFRAME_QWEN_WRITING_V2=true` cần `FIRSTFRAME_BILINGUAL_AI=true`, môi trường local, cùng model Ollama tại `http://127.0.0.1:11434` và đúng digest. Khi có đủ cờ, tra danh sách model cục bộ trước khi chọn. Đã đối chiếu V2 của lệnh tay và nháp trên cả hai model bằng metadata, không sinh nội dung. PR này giữ hợp đồng và prompt V1. Các chức năng mới sẽ được triển khai riêng từ PR 6.
- Sau squash vào `dev`, khóa SHA cùng mã băm công cụ. Đo B0 theo lịch đã đăng ký bằng `--mode live --profile v1 --bilingual --model MODEL --case ID --max-calls 32 --out DIR`, mỗi lượt một thư mục mới. Với K, người giữ đề thêm `--holdout FILE --holdout-sha256 SHA256`. Lưu nguyên liệu và hồ sơ ngoài Git. Hai tác nhân AI chấm riêng bản công khai, kết quả sơ bộ. K được niêm phong theo giao thức.
- Xem diff, SHA, kiểm tra và trạng thái squash trên PR. Chỉ đưa vào `dev` khi đủ review và CI áp dụng thành công.
