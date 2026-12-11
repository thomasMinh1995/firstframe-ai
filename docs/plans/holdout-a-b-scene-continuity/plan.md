# Nghiệm thu tính liền mạch A/B (#330)

Nhánh `fix/holdout-a-b-scene-continuity` từ `dev` `52a9b4ca43acaa0afc372d602cd7938d38b11e31`. #329 đã squash qua #332 sau 4/4 CI. Dự toán 340 dòng thêm và xóa.

- Nếu đề xuất vượt hoặc thiếu điểm cắt hành động hay âm thanh đã khóa, sửa riêng cảnh sai. Dùng yêu cầu của cảnh, trạng thái vào từ cảnh trước và nhịp cuối đã khóa. Giữ nguyên các cảnh qua cổng. Kiểm lại toàn bộ thứ tự và điểm cắt trước khi bàn giao.
- Writer dùng lại các nhịp của dàn cảnh đã áp dụng cho những cảnh có mốc cắt rõ. Đặt diễn xuất hoặc thoại ở phần trước cắt. Kiểm riêng phim có kết bằng âm thanh, mốc đặt đạo cụ và ngữ cảnh cảnh cuối.
- RED rồi GREEN với `tests/test_outline_cut_handoff.py` và `tests/test_short_film_ending.py`. Kỳ vọng chỉ đổi cảnh lỗi và Writer giữ được hành động cuối dù dàn cảnh bắt đầu từ đề xuất AI. Kiểm backend, chuỗi frontend và browser 320/390 px qua SQLite tạm.
- Sinh A/B từ brief gốc qua dàn cảnh mới, Writer và PDF. Chấm 5 mốc ở từng đầu ra và đọc diễn tiến mở, thân, kết. Đối chiếu checkpoint Story Plan bằng Langfuse, bản ghi Dataset cho dàn cảnh và Writer, và giới hạn ngữ cảnh cảnh ba của A. Lưu bằng chứng ca kiểm cuối ngoài Git.

## Kiểm tra ứng viên

- RED trên `52a9b4c`. Yêu cầu sửa cảnh hai nhận 422 vì lặp cả dàn cảnh cũ. Writer của cảnh cuối thiếu `approved_beats` cho điểm cắt âm thanh trên dàn cảnh sinh bằng AI.
- GREEN với 54 kiểm thử trong bốn suite liên quan. Lượt sửa giữ cảnh hợp lệ, bỏ nhịp vào bị diễn lại khi câu trùng, gắn nhịp kết một lần và giữ thứ tự ở Writer. Frontend qua bốn bước kiểm và 48/48 lượt trình duyệt.
- Đợt thử đầu cho thấy model có thể lặp hành động vào hoặc ra trong cả lượt sửa riêng. Đã thu hẹp ngữ liệu từng cảnh và kiểm trường hợp câu điểm dừng được model tự thêm. Nghiệm thu A/B vẫn được kiểm trên đầu ra thật.
- Hai lỗi từ lượt thử tiếp: lời góp ý diễn đạt lại cùng hành động thành mốc bị khóa thứ hai, và reviewer bác một cảnh chỉ bằng chính câu kết đã khớp. Hai hồi quy đỏ đã chuyển xanh. Brief đã lưu là nguồn của mốc khóa, còn nhận xét cần dẫn chứng cho sai lệch thực tế. Qua 83 kiểm thử liên quan sau thay đổi.

## Tiếp tục PR #333

Sửa ngay trên `fix/holdout-a-b-scene-continuity` (head `12e29e4`), issue #330, base `dev` `52a9b4c`. Dự toán tối đa 499 dòng cho toàn PR, gồm 248 dòng đang có.

1. Giữ trực tiếp diễn tiến và mốc cắt đã chốt trong Story Plan khi brief giao rõ từng cảnh. Căn chỉnh trước checkpoint và trước khi gửi critic để hai bản đọc cùng nội dung. Giữ trường hợp brief còn mở và các bản tác giả đã sửa.
2. Dùng bản yêu cầu từng cảnh trong lúc sinh dàn cảnh. Kiểm lần xuất hiện đầu của hành động hoặc âm thanh đã khóa, kể cả khi được diễn đạt lại. Chỉ sửa đề xuất AI khi có dẫn chứng gắn đúng cảnh và đúng câu. Chặn lời chỉ dẫn dùng để sinh cảnh trong diễn tiến trước Writer. Viết hồi quy cho lần thu/phát lặp, mốc ghép với trạng thái đạo cụ và thao tác hợp lệ đứng trước điểm cắt.
3. Chạy RED trên `12e29e4` và GREEN với cùng kỳ vọng, sau đó chạy bộ backend, chuỗi frontend và trình duyệt 320/390 px. Tự review diff của đúng SHA trên GitHub và kiểm bốn CI.
4. Chạy A/B từ brief v1 gốc qua Story Plan mới, dàn cảnh sinh mới, Writer và PDF trên ứng viên cuối. Đối chiếu checkpoint Langfuse, bản ghi Dataset và PDF. Chấm chủ thể, thứ tự, trạng thái khi cắt và tính duy nhất của mốc. Báo riêng chất lượng kể chuyện và thời lượng. Chỉ squash vào `dev` sau khi cùng một cấu hình nghiệm thu giữ đủ 5/5 mốc ở các đầu ra. Giữ brief kiểm cuối và bằng chứng ngoài Git.

- RED trên `12e29e4`. `test_story_plan_and_critic_keep_the_authored_scene_ending` nhận phần mở từ model thay cho mốc niêm phong. `test_writer_checks_the_saved_action_cut` nhận 200 dù đã chạm bàn một lần hoặc có “chạm vào câu cuối”. Các ca này chuyển xanh sau khi căn chỉnh checkpoint và đưa kiểm diễn tiến vào cổng chung. Kiểm thêm bằng chứng đúng nguyên câu và đúng mốc, hai âm thanh khác nhau và hai thiết bị khác nhau.
- Prompt nền của Story Plan giữ được các fingerprint đã công bố. Chỉ brief có đủ phân cảnh và mốc đã chốt nhận dữ liệu hướng dẫn thêm. Frontend qua 37 suite, trình duyệt 48/48 ở 320/390 px.
- RED trên `b7e2749` cho biến thể âm thanh bắt đầu vang và lần đặt đạo cụ đúng chỗ trước câu chạm. GREEN sau khi nhận diện cùng sự kiện và giữ phần chuẩn bị trước mốc. Với liên hệ đã xác minh giữa việc đặt đạo cụ và mốc chạm rời, Story Plan đưa cả hai vào cùng phần kết. 98 kiểm thử liên quan đã qua.
