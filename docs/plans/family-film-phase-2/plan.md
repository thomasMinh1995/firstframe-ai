# Phase 2 · Thời lượng và diễn biến phim gia đình

Sau [#450](https://github.com/thomasMinh1995/firstframe-ai/pull/450) squash vào dev tại 1b3e9c6. Giữ #385 nháp. Không gắn billing Gemini.
Thứ tự #406 nhập → xuất và trace → #407 mạch truyện → #408 chia thời gian → kiểm dàn cảnh → #357 đối đáp → nhịp kết. Các PR sau chờ squash nền trước. Dùng SQLite và fixture mới, tắt dotenv, giữ nguồn hồi quy A/B ngoài Git.
Kiểm pytest, pnpm typecheck, lint, test, build, git diff --check, mobile 320/390 px, tự rà GitHub và CI. Giới hạn 499 dòng mỗi PR.

### PR 3 · #406 · [Mẫu](pr-3-body.md)

`feat/support-two-to-seven-minute-briefs` → dev `1b3e9c6906c374043035645c2dbe0c8bae759b47`. Dự toán 270 dòng thêm và xóa. Chọn một số hoặc khoảng 120–420 giây, để trống theo brief, sửa sai và mở lại. Ngăn lưu số ngoài biên hoặc mâu thuẫn, giữ mặc định và bản cũ. Mẫu từ trường Chất liệu của Workspace và phim gia đình trong demo. Theo DESIGN.md, dùng lại trường, chữ phụ, cảnh báo và focus có sẵn. Kiểm Tab, Enter, tương phản và trạng thái lưu trên mobile. Nền cũ bỏ qua mục tiêu trên 180 và chấp nhận giá trị sai. Sau sửa đồng bộ từ brief tới bản đọc.

Kiểm đỏ trước khi sửa rồi xanh trên cùng kỳ vọng bằng `python -m pytest -q tests/test_screenplay_duration.py`.

#### Cùng PR 3 · Theo mục tiêu đến bản chọn

Phần nhập và xuất dùng chung film_duration và bài kiểm thử xuyên suốt. Gộp PR 4 dự kiến vào PR 3 cho #406, dự toán mới 460 dòng. Giữ SHA, nhánh và thân PR 3, không đổi giao diện dữ liệu. Đỏ trên dev bằng `python -m pytest -q tests/test_duration_handoff.py` khi trace thiếu mục tiêu hoặc dùng sai nguồn. Khi xanh, kiểm theo từng bước và tự động, chặn tiếp tục sai thời lượng, giữ lịch sử và PDF cũ. Giữ riêng dữ liệu thử nếu chưa có trace staging cho mã mới.

**Rà trước PR** · Giới hạn đổi cùng mục tiêu và bản xuất. Kiểm tên trường trong ý tưởng tự do và giá trị của lựa chọn. Khi đổi mục tiêu, lưu Story plan cũ vào lịch sử, giữ dàn cảnh và kịch bản cho tới khi tác giả xác nhận bắt đầu lại. Kiểm cử chỉ, Tab và Enter trên [390 px](406-390.gif) và [320 px](406-320-09-nhan-ban.png). Dữ liệu giao diện từ Workspace, mẫu *Chiếc cúc áo* và fixture *Lá thư ngày mưa*. Dùng lại màu chữ, cảnh báo, nút và focus theo DESIGN.md. Trace kiểm bằng sink staging với mô hình giả. Sau squash cần đối chiếu trên VM.
