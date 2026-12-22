# PR 16 · Chỉ yêu cầu AI viết lại một câu thoại

Closes #709

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/single-dialogue-replacement` → `dev` · Sau khi squash PR 7, 11, 12 · Dự toán +342 / −66 = 408 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền thực hiện `4631aa31d2714cf2fd65f83269e86464d51e0901`.

## Phạm vi và điều kiện nhận

**Hệ thống sở hữu ID, người nói và bản gốc. Giữ đúng phạm vi đến khi lưu.**

- Thêm `single_dialogue.py`, nối vào `screenplay_writing.py` và cập nhật dấu nhận dạng trong `writing_profile.py`. Dùng lại kiểm tra phạm vi và nguồn. Hai đường nhận phương án đều đi qua `validate_preview`.
- Kiểm scene, scope, nguồn, note và khóa trước gửi. Hợp đồng một khối thoại chỉ nhận text. Server lắp lại BlockRevisionResult từ bản chụp đã kiểm. Từ chối rỗng, không thay đổi, sai người, đổi ngoài phạm vi và câu không ngắn hơn khi lệnh yêu cầu rút ngắn. Kiểm lại khi áp dụng, giữ nguyên sửa nhiều khối.
- **Quay lui** — Tắt `FIRSTFRAME_QWEN_WRITING_V2` trước khi phát lệnh mới để dùng hợp đồng sửa khối đầy đủ. Không nhập lại phương án cũ vào nguồn mới.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_single_dialogue_text.py tests/test_screenplay_revisions.py tests/test_screenplay_writing.py tests/test_bilingual_screenplay_writer.py tests/test_screenplay_selection.py
```

- RED dự kiến — Model cần chép ID hoặc expected mới làm được một câu, trả thêm khối, đổi vai, lặp nguyên văn hoặc viết dài hơn. Tác giả đổi nguồn giữa chừng. Có lời khóa bị bọc nhãn người nói.
- GREEN cần đạt — Một lệnh hợp lệ chỉ đổi đúng một trường text sau khi nhận. Không gọi trên lời khóa, không yêu cầu model quản lý ID, chặn bản cũ. Nhận trùng an toàn. Xem trước, quay lại, giữ bản đang viết, hoàn tác đúng phạm vi. Đo độ dài ở bước này. Giữ việc đọc đối chiếu nghĩa với model thật cho đợt đánh giá.
- Ở frontend chạy `node tests/dialogue-revision.browser.cjs` và `node tests/revision-targets.browser.cjs`. Thử đổi cảnh khi chờ, chỉnh nguồn sau xem trước và đóng mà chưa lưu.
- Trên `4631aa31d` RED 53 thất bại, 108 qua. GREEN 161 qua. Cả 13 câu khóa và 2 lệnh trỏ sai cảnh bị chặn trước khi gửi. Tám đối chứng tự do hoặc khóa ở cảnh khác đi đúng một lần.
- Trên HTTP giả qua Ollama, 3B và 7B cùng giảm từ V1 sang V2 với câu tiếng Việt 9.533 → 2.223 byte và câu tiếng Anh 9.225 → 2.194 byte. Mỗi ca chỉ gửi một lần, V2 không gửi ID và schema chỉ nhận text. Không đo token, tốc độ hay chất lượng.
- Trong bản sao local tắt dotenv, dùng SQLite và dataset tạm, provider giả. Toàn bộ backend 5852 qua, 1 bỏ qua, 7 cảnh báo. Frontend theo lockfile, kiểm kiểu, lint, 50 bộ test, build và diff sạch. Chrome 320, 390, 1440 px, bộ chọn tắt và bật, 16 tổ hợp ngôn ngữ, bàn phím, lưu chậm và 56/56 ca mobile. Cập nhật bài điều hướng cũ cho bước đang mở và hộp thoại mobile, từ 22/30 lên 30/30. Đổi cảnh khi chờ, quay lại, tự sửa, nhận rồi hoàn tác đều giữ đúng phạm vi. Đã chạy lại riêng và cả bộ sau lỗi kết nối fixture và timeout bấm Hoàn tác ở 390 px. PR 17 sẽ kiểm cả sau lưu tự động. Tương phản chữ 13,20∶1, viền tiêu điểm 6,47∶1.
- Diff thực tế `+477 / −22 = 499` dòng, gồm tài liệu và kiểm thử. Xem [kế hoạch](plan.md) và lịch sử PR liên kết với #709 để đối chiếu head, review, CI và SHA squash trên `dev`.
