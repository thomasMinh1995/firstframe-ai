# PR 10 · Giữ nguồn đúng khi dàn cảnh và nhận cảnh

Closes #673

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/bind-outline-to-intent` → `dev` · Sau khi squash PR 9 · Dự toán +319 / −59 = 378 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `44de81f159d19a5b47e037cb072e49d753b66286`.

## Phạm vi và điều kiện nhận

**Bắt xung đột ngay ở đề xuất, kiểm lại khi nhận và giữ nguyên sửa tay.**

- `backend/app/application/scene_suggestions.py`, `adoption_language.py`, `draft_workflow.py` và điểm nhận dàn cảnh trong `api/routes/projects.py`.
- Kiểm nguồn trước khi gợi ý. Chỉ đưa hành động liên quan, điều cần giữ và điểm cắt đúng cảnh. Tái kiểm sau xử lý điểm cắt, trước khi trả, khi nhận gợi ý và khi sao chép vào nháp. Tách trường giữ nguyên từ AI khỏi phần tác giả vừa sửa. Tính cả lần sửa dàn cảnh đã có trong ngân sách.
- **Quay lui** — Về V1 trên backend tương thích. Giữ dàn cảnh hiện hành và các thao tác thủ công, không tự nhận bản đang chờ.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_intent_outline.py tests/test_scene_suggestions.py tests/test_scene_outline.py tests/test_bilingual_scene_development.py tests/test_draft_outline_status.py
```

- RED dự kiến — Dùng khung cũ mâu thuẫn với ý tưởng, một lần chuyển vật bị tách thành hai, một cảnh cuối bị đưa lên trước hoặc đổi nguồn trong lúc nhận. Thử nhận bản đã sửa tay.
- GREEN cần đạt — Không gọi từ nguồn sai đã biết. Trả đúng cảnh cần kiểm. Nhận bản AI nguyên trạng vẫn bị kiểm. Bảo toàn sửa tay, chuỗi hợp lệ và lịch sử. Cả danh sách và sửa cảnh đơn đều giữ giới hạn cảnh và số lượt.
- Trên `44de81f15`, RED 19 ca thất bại, 79 qua. GREEN 98/98 qua. Kiểm thêm 472 trường hợp từ cảnh 2 đến 60 qua cả hai hướng Việt–Anh. Chặn đủ 236 lần chuyển vật lặp và giữ 236 đối chứng. Khi phát lại với ngân sách một lượt, hệ thống chặn lần sửa tiếp theo. Sau #681, #683–685, 307 ca kiểm kết hợp thứ tự, mốc cảnh, thoại, khôi phục nháp và giới hạn số lần sửa đều qua.
- Đã chạy mục 5 của [kế hoạch](plan.md) với SQLite, dataset và provider giả cách ly, dotenv tắt. Toàn backend 5.476 qua, 1 bỏ qua, 7 cảnh báo. Frontend qua typecheck, lint, 47 suite, build và diff. Browser qua 320/390/1440 px, bàn phím, focus, lưu chậm, tách ngôn ngữ và tắt bộ chọn.
- Diff +468 / −17 = 485 dòng tính cả mẫu này. Đối chiếu lại trên GitHub trước squash.
- SHA nhánh, review, CI và kết quả squash được ghi ở PR và bảng theo dõi sau khi GitHub cấp mã.
