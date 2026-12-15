## Giữ đối đáp đúng vai và bỏ cử chỉ lặp trước điểm cắt

Closes #357

Bước 09 và 10 gộp chung do cả hai xử lý cùng các khối Writer. `fix/keep-replies-across-scene-actions` → `dev` tại `99277cf24ef8e68a188fdd24c68751a7b0ab8dd4`. Dự toán 335 dòng.

- Cho phép đáp sau một cử chỉ đã duyệt khi lượt dẫn hợp lệ của người kia ở ngay trước. Giữ nguyên phối hợp bắt buộc. Chặn đảo vị trí, mượn chủ thể, báo trước thao tác, hồi tưởng không có bằng chứng, phản ứng sau mốc. Giữ cảnh im lặng.
- So sánh người diễn và đối tượng để tránh lặp ánh nhìn hoặc tả hai lần một tiếng thở dài. Không xóa hành động tác giả.
- Bộ kiểm `backend/tests/test_response_beats.py` chạy trong clone riêng, SQLite và dữ liệu QA tạm, tắt dotenv. `python -m pytest -q tests/test_response_beats.py` trên dev trượt 14/30. Cùng bộ ca đạt 30/30 sau sửa. Sau review đã kiểm cả chủ thể đứng sau tiếng xác nhận và cách gọi tên, vai của cùng một người.

### Phát lại hai cảnh từ bản lưu 7b1e6f7, lượt 6

Dùng cùng đầu ra mô hình, đối chiếu từng khối với dàn cảnh duyệt và bản chọn cũ. Đây là điểm Writer do Codex đọc lại theo metric v1. Không tạo lượt Gemini mới trong phép so sánh này.

| Phim | Mở | Chuyển biến trước câu kết | Điểm dừng và mốc v1 |
|---|---|---|---|
| Chiếc khóa kéo | Hai lần thử, một tiếng thở dài ở khối 4, dừng tay | Ba xem, Mai nói vướng vải, cùng kéo, khóa trượt | Ba hỏi giờ đi, cắt tại câu hỏi. 9/9 → 9/9. Đọc lại khối 4 do mất câu đệm. |
| Chiếc cúc áo | Huy tự thử, thả tay | Huy muốn tự lo, mẹ khâu, Huy chưa giữ vạt cùng mẹ | Áo trên bàn, cắt tại câu hỏi mẹ. 8/9 → 8/9. Thiếu 2/action-2 từ Story Plan, brief gửi đi chưa yêu cầu chi tiết này. |

- Khóa kéo từ 1/5 lên 3/5 câu tùy chọn. Giữ lời ba đề nghị xem, Mai đáp sau khi ba ngồi, Mai kể lần kéo thất bại đã thấy ở cảnh một. Chữ “cứng” là cảm giác của Mai, có thể khiến người đọc phân vân về nguyên nhân kẹt. Loại đề nghị gỡ và lời chà nến vì việc đã xong. Giữ câu cuối ở khối 12, không thêm phản ứng.
- Cúc áo giữ 5/5. Lần lượt mẹ xin xem, con muốn tự làm, mẹ đề nghị khâu, con phản đối, mẹ dặn đi đường. Câu kết khóa riêng ở khối 12. Không chèn thêm hành động để khớp đáp án.
- Giọng Linh mô phỏng thoại. Khóa kéo từ 3,073 lên 9,109 giây, Cúc áo 10,455 giây. Theo khoảng diễn và dừng trong phiếu cũ, hai cảnh lần lượt 19–33 và 39–63 giây, 19–32 và 47–75 giây. Cả hai ngắn hơn 120–180 giây. Cần chuẩn bị cho việc đi xa rõ hơn ở phần thân và cho thấy Huy chủ động phối hợp nếu tác giả chọn. Chưa có lượt diễn người thật.

### Kiểm trước PR

- `python -m pytest -q` đạt 2.672, 1 bỏ qua, 7 cảnh báo. 497 kiểm thử liên quan đạt.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 39 bộ frontend. 50/50 bài trình duyệt 320 và 390 px đạt. Không thay UI. Tự review diff và đợi CI trên đúng head trước squash vào dev.
- Giới hạn diff. Tổng 255 dòng (thêm 245, xóa 10). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
