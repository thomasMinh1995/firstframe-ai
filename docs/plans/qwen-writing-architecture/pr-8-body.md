# PR 8 · Kiểm hành động, phủ định và điểm dừng

Closes #671

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/action-order-and-open-cuts` → `dev` · Sau khi squash PR 6 · Dự toán +343 / −45 = 388 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `1aed3ee3414e29777fde1e5bd43b8c5803b0195d`. Liên quan [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) về điểm dừng của cảnh.

## Phạm vi và điều kiện nhận

**Bắt hành động ngược, lặp, đảo chủ thể hoặc tự chốt cả hai phía của lựa chọn.**

- `backend/app/application/bilingual_continuity.py`, `outline_cuts.py` và mô-đun dự kiến `intent_events.py`.
- Đọc cả ý tưởng và câu trả lời đã chốt thay vì chỉ lấy điều cấm từ danh sách giới hạn. Chuẩn hóa hành động có chủ thể, vật, số lần, chuyển giao, thời điểm và trạng thái chưa quyết. So phủ định và hành động cấm ở cả hai ngôn ngữ. Đối chiếu theo phạm vi thực sự có bằng chứng. Không mã hóa tên ca, nhân vật hay đáp án.
- **Quay lui** — Tắt cấu hình thử nếu quy tắc tác động sai tới bản hợp lệ. Giữ ca hồi quy và sửa đúng quy tắc trước khi bật lại.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_intent_events.py tests/test_bilingual_continuity.py tests/test_critic_final_cut.py tests/test_mixed_scene_cuts.py
```

- RED dự kiến — Hai người trao vật hai lần, đảo người mời, quyết định đi hoặc ở dù còn mở, nhảy khi chưa nhảy, làm vật hoạt động trái lệnh. Thêm đối chứng chỉ nhắc đến lệnh cấm, trùng tên, điều kiện và cảnh khác.
- GREEN cần đạt — Phát hiện các mâu thuẫn có đoạn nguồn và đoạn đích. Phân biệt mở với đã chốt, hành động với câu nhắc và câu hỏi. Chưa rõ chủ thể thì không tự gán. Báo riêng ca chưa nhận diện, không đếm lặp giữa các bản tóm tắt.
- Trên `1aed3ee34`, RED 67 ca thất bại, gồm 62 ca thiếu bộ kiểm và 5 ca Writer bỏ lọt, 159 ca nền qua. GREEN 226/226 qua kể cả 5 ca kiểm bổ sung về đóng và mở. Đã kiểm riêng 720 biến thể trao vật VI/EN, gồm cả đảo vai và lặp, trên dữ liệu tổng hợp. Phân biệt mâu thuẫn có đoạn trích với dữ kiện chưa nhận diện. Giữ V1 và bộ kiểm hành động hiện có. Kiểm điểm dừng dùng lại dữ kiện cảnh từ PR 6–7.
- Đã chạy mục 5 của [kế hoạch](plan.md) với SQLite, dataset và provider giả cách ly, dotenv tắt. Toàn backend 5.338 qua, 1 bỏ qua, 7 cảnh báo. Frontend qua typecheck, lint, 47 suite, build và diff. Browser qua 320/390/1440 px, bàn phím, focus, lưu chậm, tách ngôn ngữ và tắt bộ chọn.
- Diff +468 / −7 = 475 dòng tính cả mẫu này. Đối chiếu lại trên GitHub trước squash.
- SHA nhánh, review, CI và kết quả squash được ghi ở PR và bảng theo dõi sau khi GitHub cấp mã.
