# Kiểm điều kiện thực hiện trước điểm dừng

- Fix #725 trên nhánh `fix/verify-action-prerequisites-before-writer`, base `dev` tại `ad101f858a8c2a8a0bab3301506ca481e2c7c19c`. [Một PR độc lập](pr-1-body.md), dự toán 245–405 dòng thêm và xóa, tối đa 499. Liên quan #740. Phát lại bản ghép với #729, #745, #757 sau khi kiểm riêng trên dev.
- Ở hai ca công khai, câu cuối được giữ nhưng hành động trước đó bị đổi. Một đề xuất góp tay cùng mẹ nằm sau lúc đặt áo. Trong dàn cảnh, cầm kim để xỏ được tính như đã xỏ. Ở ca chia phần, hai vật không có sẵn thay thế hai vật tác giả cho sẵn.

## Trình tự

1. Chạy `python -B -m pytest -q tests/test_work_prerequisites.py` trên dev trong checkout và SQLite riêng. Cần thấy đỏ ở nhịp góp tay, thiếu thao tác trước khi khâu và phủ định vật sẵn có. Có mẫu đối chứng đổi người, đạo cụ, cấm tiếp xúc, lời kể, thao tác đã thực hiện và sai cảnh.
2. Chỉ gắn nhịp hỗ trợ đã được đề xuất vào đúng công việc và đúng người. Không di chuyển một việc có thời điểm riêng, suy thêm nhân vật hay dựng hành động từ đáp án. Nếu thiếu căn cứ, giữ quyền quyết định cho tác giả. Khi phục hồi nhịp ở dàn cảnh, phân biệt một tên chỉ nơi ngồi với người đã tham gia.
3. Kiểm ràng buộc chính tác giả đặt cho cảnh. Tách ý định khỏi việc đã làm và bắt mâu thuẫn rõ với số vật có sẵn. Nêu đúng câu ở đúng cảnh để dùng lượt sửa tự động hiện có, không thêm lượt gọi riêng. Giữ nguyên cảnh đạt, khóa kết, thoại, prompt và schema.
4. Chạy lại tập đỏ, các test liên quan, backend và frontend, Chrome 320/390 và CI. Phát lại dữ liệu đã lưu để kiểm cả chủ thể, thứ tự và thoại. Kiểm độ chênh với dev và bản ghép trước, không đổi metric để làm đẹp kết quả.
5. Chạy lại sáu brief qua API cô lập trên VM staging, dàn cảnh mới, không góp ý thủ công. Ghi mốc sai đầu tiên, thời lượng, PDF nếu có và trace riêng theo [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md). Gemini Developer không gắn billing. Giữ ca kiểm cuối và dữ liệu thô ngoài Git.

## Trường hợp hai người trong cùng một câu

- Phát lại đề xuất có người ra hiệu và người bấm dừng nối bằng dấu phẩy. Tách đúng vế ra hiệu khỏi thao tác dừng mà tác giả đã khóa. Giữ mốc dừng một lần, không mở thêm lượt biểu diễn hoặc tự hoàn thành khi người thao tác sai.
- Thử trước trên dev bằng `python -B -m pytest -q tests/test_work_prerequisites.py`. Kiểm ngược trường hợp thiếu đồng ý, đổi người, phủ định, đảo nhịp, đã có tín hiệu hoặc thêm hành động sau mốc. Giữ riêng kết quả của lượt đã chặn và dàn cảnh sinh mới sau sửa. Dự kiến 350–455 dòng cả PR.

## Giữ cảnh kế tiếp đã đúng hướng

- Nếu cảnh yêu cầu chuyển vật về vùng sáng, đích có thể là một vị trí được nêu rõ có ánh sáng. Đối chiếu đúng mệnh đề di chuyển. Không dùng vùng xuất phát hay một việc khác về sau để chứng minh hướng đi. Kiểm cả chuyển tới chỗ tối, phủ định và hướng trái phải. Chỉ yêu cầu sửa cảnh thật sự sai thứ tự. Giữ lệnh hồi quy trên và giới hạn 499 dòng.

## Bổ sung sau khi phát lại thao tác của hai người

Trên [#770](https://github.com/thomasMinh1995/firstframe-ai/pull/770) tại `ee99e91580`, CI đạt 4/4. Bản ghép vẫn bỏ mất việc người con giữ vạt áo lúc mẹ khâu do chỉ thấy tên người con ở câu mẹ nhìn sang. Giữ nguyên nhánh và nền. Dự kiến thêm dưới 95 dòng, tổng thay đổi của PR dưới 500 dòng.
1. Kiểm đỏ trên đầu PR và nền với mẫu tự tạo trong `tests/test_work_prerequisites.py`. Giữ người thực hiện khác với người được nhìn. Chỉ gắn lại phần việc đã chốt khi xác định đúng chiếc áo, thao tác duy nhất và người khâu.
2. Giữ nguyên ánh nhìn, vị trí đặt áo, câu kết và các cảnh khác. Chặn suy diễn khi đổi chủ thể, sai áo, nhiều lần khâu hoặc tác giả cấm góp tay. Chạy lại bộ kiểm, đọc diff và CI rồi đối chiếu riêng lượt cũ với sáu ca sinh mới.

## Kiểm thỏa thuận trước khi chuyển vật

Phát lại lượt thứ chín cho thấy một người nói với người kia bằng tên. Bộ lọc chống lặp nhận ra câu ấy nhưng bước kiểm thỏa thuận bỏ qua, khiến Writer phải viết lại câu vừa bị lọc. Mở rộng #770 trên đầu `d99fa28a` trong 44 dòng còn lại.
1. Tạo mẫu độc lập, kiểm đỏ trên đầu PR và dev. Chỉ nhận lời nhờ trực tiếp khi đúng hai vai, có người nghe xác định và hành động rõ. Câu kể, dự định và lời phủ định không đủ.
2. Cặp hợp lệ chỉ xuất hiện một lần, đúng thứ tự trước động tác. Thiếu lời xác nhận phải dừng ở dàn cảnh. Kiểm phát lại, đơn vị, trình duyệt, CI và sáu brief mới theo kế hoạch trên.
