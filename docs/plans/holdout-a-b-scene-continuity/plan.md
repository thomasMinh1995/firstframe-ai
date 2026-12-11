# Giữ tính liền mạch A/B (#330)

Tiếp tục PR #333 trên `fix/holdout-a-b-scene-continuity`, từ head `12e29e4`, base `dev` `52a9b4ca43acaa0afc372d602cd7938d38b11e31`. Cổng #329 đã vào `dev` qua #332. Toàn PR tối đa 499 dòng.

1. Giữ diễn tiến đã khóa theo cảnh trong Story Plan trước checkpoint và trước critic. Áp dụng khi brief có đủ cảnh và mốc rõ. Giữ quyền sửa riêng của tác giả và các phần họ còn để mở.
2. Kiểm lần đầu xuất hiện của hành động hoặc âm thanh khóa trên dàn cảnh. Giữ thao tác chuẩn bị, bỏ lần diễn lại và chặn chỉ dẫn viết trong diễn tiến. Khi sinh riêng cảnh, dùng trạng thái vào và để hành động của cảnh sau đúng vị trí. Writer giữ các nhịp đã duyệt đến PDF.
3. Chứng minh đỏ và xanh với `tests/test_outline_cut_handoff.py` và `tests/test_short_film_ending.py`. Chạy pytest, chuỗi frontend và browser 320/390 px trên SQLite tạm. Tự review diff, đối chiếu SHA và bốn CI.
4. Chạy A/B từ brief gốc qua Story Plan mới, dàn cảnh sinh mới, Writer và PDF. Đối chiếu trace Langfuse, Dataset và nội dung PDF. Chấm đúng chủ thể, thứ tự, trạng thái và một lần thực hiện mỗi mốc. Báo riêng chất lượng và thời lượng. Chỉ squash khi đạt 5/5 và CI xanh. Bằng chứng riêng giữ ngoài Git.

## Hồi quy

- Trên `52a9b4c` Writer chưa giữ điểm cắt âm thanh từ dàn cảnh AI. Trên `12e29e4` Story Plan vượt mốc và Writer nhận dàn cảnh chứa lần chạm lặp hoặc chỉ dẫn. Trên `b7e2749` bộ kiểm còn lọt lần đặt đạo cụ vào đúng chỗ và chưa nhận cách diễn đạt âm bắt đầu vang. Trên `43e0ddc` nhịp ghép bấm phát rồi âm vang bị cắt mất thao tác bấm. Trên `14b3e47` còn lọt lần đặt cùng đạo cụ với trạng thái khác và lần dừng rút gọn. Trên `6e9170a`, sinh lại riêng cảnh từ chối một lần chạm có thể chuẩn hóa. Trên `4687ca7`, hồi quy đỏ bắt cách diễn đạt “dừng nỗ lực” lặp lần dừng.
- Sau sửa, cổng nhận đúng bằng chứng ở đúng cảnh và giữ thao tác chuẩn bị ngay cả khi cùng câu với mốc. Góp ý dùng lời khác không tạo khóa mới. Prompt nền Story Plan giữ fingerprint của bộ kiểm đã công bố. Frontend qua 37 suite và browser 48/48 ở 320/390 px.
