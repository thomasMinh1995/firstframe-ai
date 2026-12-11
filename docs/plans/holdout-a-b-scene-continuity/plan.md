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
