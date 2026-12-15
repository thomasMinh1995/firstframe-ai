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

### PR 5 · #407 · [Mẫu](pr-5-body.md)

`feat/plan-family-story-turns` → dev `afca2e37b91a13abb9620240017b41842d268b63`. Dự toán 395 dòng thêm và xóa. Giữ sự kiện và điểm dừng tác giả đã chốt. Lưu lựa chọn và hệ quả có căn cứ làm thay đổi quan hệ trước kết. Bản thiếu chất liệu hoặc cần mở rộng phải hỏi tác giả. Cùng một bản cho Critic và dàn cảnh. Đỏ khi phần thân bị ghi đè hoặc thiếu phản ứng vẫn được duyệt tự động.

Kiểm đỏ trước khi sửa rồi xanh trên cùng kỳ vọng bằng `python -m pytest -q tests/test_family_story_turns.py`.

[#451](https://github.com/thomasMinh1995/firstframe-ai/pull/451) · 9de34f1 · đủ 4 CI, squash afca2e3. #385 giữ nháp.
#407 · Phát lại ngoại tuyến 6 hồ sơ 25be508. So với 12 đầu vào đã lưu, prompt mới thay đổi, không suy diễn đầu ra mới của model. Đối chiếu nội dung trước và sau từng mốc với thẻ gốc. Cả 6 đầu vào Critic khớp bản vừa lập. Hai ca hỏi ở cuối dừng ngay tại câu hỏi. Ca ba cảnh giữ phản ứng trước mốc ở cảnh giữa, bỏ phần lặp hành động khóa. Phần thân thiếu chất liệu dừng để tác giả sửa trước dàn cảnh.

### PR 6 · #408 · [Mẫu](pr-6-body.md)

`feat/allocate-time-by-scene-purpose` → dev `2e544e908735a06b99e61de4cda79eccc048adba`. Dự toán 464 dòng thêm và xóa. Gộp bước 07 và 08 (#408) vào cùng lần áp dụng dàn cảnh nếu dưới 499 dòng. Nếu vượt giới hạn, tách theo mẫu 7 trước khi mở PR. Phân bổ thời lượng theo số nhịp và vai trò, khóa theo ID cảnh được duyệt, giữ tổng khi lẻ và khi sửa cảnh. Kiểm hành động, thứ tự và mốc cho bản thô, bản sửa và trước Writer. Nền đỏ khi thiếu phân bổ đã lưu, bỏ qua quyết định trước mốc hoặc chặn nhầm hướng đi. Kiểm lại đầu vào, trace, 3+1 mẫu và bản cũ.

Kiểm đỏ trước khi sửa rồi xanh trên cùng kỳ vọng bằng `python -m pytest -q tests/test_scene_allocations.py tests/test_pre_cut.py`.

[#452](https://github.com/thomasMinh1995/firstframe-ai/pull/452) · 5d431f4 · 4/4 CI, squash 2e544e9.
#408 · Bước 07 và 08 dùng chung dàn cảnh và bộ kiểm trước Writer, gộp hai mẫu 6 và 7. Mục tiêu trước sinh là dự kiến. Sau duyệt, dùng số giây tính theo hành động và ID cảnh. Không suy thời lượng thực từ phân bổ. Với brief thiếu chất liệu, giữ câu hỏi của #407.
Phát lại 3 request và đối chứng. 3 ứng viên bị chặn, đối chứng qua. Kiểm cả từng cảnh. Một phát hiện thêm ngoài đáp án là thiếu quan sát trước khi chuyển vật. Giữ nguyên bộ v1. Đầu ra chưa ghép câu do hệ thống chèn là unverified, xác nhận lần nữa sau ghép. Lưu riêng kết quả QA.

### PR 8 · #357 · [Mẫu](pr-8-body.md)

`fix/keep-replies-across-scene-actions` → dev `99277cf24ef8e68a188fdd24c68751a7b0ab8dd4`. Dự toán 335 dòng thêm và xóa. Gộp bước 09 và 10 trong cùng bộ phát triển nhịp của Writer. Giữ lượt đáp hợp vai cách một cử chỉ, kiểm hồi tưởng có căn cứ, giảm ánh nhìn lặp mà vẫn giữ nguyên hành động tác giả. Phát lại hai ca, ghi từng câu thoại, đọc diễn mô phỏng, đối chiếu mốc theo v1.

Kiểm đỏ trước khi sửa rồi xanh trên cùng kỳ vọng bằng `python -m pytest -q tests/test_response_beats.py`.

[#453](https://github.com/thomasMinh1995/firstframe-ai/pull/453) · 97f884e · 4/4 CI, squash 99277cf.
#357 · Gộp mẫu 8 và 9. Cùng lượt phát lại hai cảnh kiểm cả thoại lẫn nhịp lặp. 14/30 kiểm thử mới trượt trên dev, 30/30 đạt sau sửa. Đối chiếu chi tiết trong [phiếu PR](pr-8-body.md). Phiếu đọc của Codex theo metric v1 tách biệt với việc dò nguyên văn. Hai phim giữ 4/4 điểm dừng, cùng thiếu thời lượng. Chưa có hai phiếu người đọc độc lập. Không thay đổi đáp án hay lấy thời lượng giao cho cảnh làm thời gian diễn thực.
