# PR 13 · Thử khung ba mốc cho một khoảnh khắc

Closes #706

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`feat/action-first-story-plan` → `dev` · Sau khi squash PR 9, 12 · Dự toán +365 / −54 = 419 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `4d64ac15fd4f00f5e4fe88d9b75acf78b5734792`.

## Phạm vi và điều kiện nhận

**Thử một lần sinh, giữ đầu, giữa, điểm dừng cùng tựa và logline, đo đủ chi tiết.**

- `backend/app/application/workflow.py`, `bilingual_story.py`, bộ chuyển đổi mới `moment_plan.py`, chỉ dẫn riêng và tài liệu hợp đồng.
- Thêm đường một lần sinh cho khoảnh khắc ngắn theo quy tắc ở tài liệu kiến trúc. Yêu cầu tựa, logline và ba mốc, kết bằng hành động nhìn thấy. Ánh xạ trực tiếp về ba PlanSection với tên ổn định. Không dựng mục trống giả, không biến ending thành yêu cầu giải quyết, không gọi bù để điền nhóm khác.
- **Quay lui** — Chọn hợp đồng đầy đủ tại thời điểm khóa cấu hình, vẫn đọc bản ba mốc đã lưu. Không chuyển âm thầm dữ liệu cũ.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_moment_plan.py tests/test_structured_output_contracts.py tests/test_bilingual_planning.py tests/test_story_plan_review_contract.py tests/test_story_turn_guidance.py
```

- RED dự kiến — Đề một khoảnh khắc vẫn bị buộc 11 nhóm hoặc bản gọn không đi được tới checkpoint và góp ý. Thử biên 599/600/601, đề phân cảnh, thời lượng, tiêu đề khóa và lỗi giữa mạch.
- GREEN cần đạt — Khung gọn đi hết bước đọc, sửa, góp ý, dàn cảnh và lưu. Hợp đồng cũ giữ nguyên cho đề không hợp lệ. Không mất trường tác giả cần. Một lần gửi mỗi nhánh. Chỉ chọn ứng viên sau đối chứng PR 18 trên từng model.
- Chạy `node tests/first-story-plan-adoption.browser.cjs` trong frontend với fixture ba mốc và mười mục. Kiểm thẻ sau khôi phục, không tái dùng chỉ mục khác bản.
- Trên `4d64ac15f` RED 32 thất bại, 98 qua. GREEN 130 qua. Chạy lại sau #711, thêm 107 ca luồng, checkpoint và lập khung đều qua. Kiểm biên NFC 599/600/601, lời dặn dài, phân cảnh và tựa khóa. Khung sai dừng trước checkpoint, lỗi góp ý giữ khung. Đã thử lưu, sửa, góp ý lại, khôi phục, dàn cảnh và PDF.
- Cùng đề giả lập bằng tiếng Anh, thân JSON của một yêu cầu qua HTTPX giả cho cấu hình 3B giảm từ 11.108 xuống 2.918 byte, 7B từ 27.993 xuống 2.918 byte. Mỗi tuyến gửi đúng một lần. Chưa đo token, độ trễ, chất lượng hay chọn tuyến cho G2.
- Trong bản sao local tắt dotenv, dùng SQLite và dataset tạm, provider giả. Toàn bộ backend 5680 qua, 1 bỏ qua, 7 cảnh báo. Frontend theo lockfile, kiểm kiểu, lint, 49 bộ test, build và diff sạch. Chrome 320, 390, 1440 px, bộ chọn tắt và bật, 16 tổ hợp ngôn ngữ, bàn phím, lưu chậm và 56/56 ca mobile. Thử chuyển khung 3 → 10 → 3 trong cùng dự án trên cả ba cỡ màn hình, kiểm lại chỉ mục và nội dung thẻ sau khôi phục. Ruff không thêm lỗi trên các tệp đã sửa.
- Diff thực tế `+433 / −35 = 468` dòng, gồm tài liệu và kiểm thử.
- Xem [kế hoạch](plan.md) và lịch sử PR liên kết với #706 để đối chiếu head, review, CI và SHA squash trên `dev`.
