# PR 3 · Khóa ma trận và các bước bắt buộc

Closes #637

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`feat/qwen-g2-journeys` → `dev` · Sau khi squash PR 2 · Dự toán +360 / −51 = 411 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền triển khai `3a775adde18cfeaadc4781749f965802856c26f4`.

## Phạm vi và điều kiện nhận

**Giữ đúng 48 lượt riêng mỗi đợt, thiếu bước nào cũng được ghi nhận.**

- `backend/scripts/check_writing_language.py`, mô-đun mới `scripts/qwen_journeys.py` và fixture giả trong `backend/tests`.
- Tạo danh sách L, H, K đã khóa, truyền vào ứng dụng chỉ ý tưởng và đích. Giữ kiểm mã băm bộ cũ. Chuyển ngoại lệ H1 sang metadata đường đã duyệt để hỗ trợ K1. Theo dõi tác vụ trước và sau nhận nháp, so `write` và `review.children` theo ID với toàn bộ cảnh ứng viên, các bản rà đã lưu và yêu cầu sửa đúng thoại. Tách băm công cụ, bộ đề, nhật ký từng bước. Bảo toàn CLI 34 ca cũ.
- **Quay lui** — Dừng dùng ma trận mới và giữ chứng cứ đã chạy. Không suy K từ H hoặc đổi điểm cũ.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_qwen_journeys.py tests/test_writing_language_benchmark.py tests/test_draft_runs.py
```

- RED dự kiến — Cho nháp báo ready khi thiếu một mục review, thiếu lời tự do, hoặc một mã im lặng không có tiền tố H1. Gài chuỗi đáp án giả và khóa trùng.
- GREEN cần đạt — Có đúng 48 khóa riêng, hai bảng 32 giao nhau đúng 16 L. Kiểm cả tay và nháp. Đường thiếu bước không được tính xong. Cả H1/K1 bỏ sửa, các ca khác vẫn cần mục sửa và góp ý lại. Không có đáp án, mã bộ, bản dịch cặp trong request.
- RED trên `3a775ad` — 18 ca mới trượt do chưa hỗ trợ bộ kín, chưa kiểm chứng cứ từng cảnh và phạm vi sửa, 43 ca cũ qua. GREEN — 61/61, sau khi thêm kiểm bản rà trùng hoặc thiếu, 62/62 qua.
- Phát lại 32 ca cũ, 273 bước và 0 lần gửi thật. Kiểm SHA-256 từng tệp. Hai lần mô phỏng trên cùng fixture và đồng hồ cố định khớp 129 yêu cầu sau chuẩn hóa ID giữa nền và thay đổi. Đối chiếu cấu trúc cùng mã băm 4 cặp kín mà không xuất nội dung. Dùng `--case matrix --holdout FILE --holdout-sha256 SHA256` cho 48 ca, bỏ hai tùy chọn cuối để chạy 32 ca công khai.
- Xem diff, SHA, kiểm tra và trạng thái squash trên PR. Chỉ đưa vào `dev` khi đủ review và CI áp dụng thành công.
