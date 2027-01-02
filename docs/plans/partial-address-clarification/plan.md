# PR 9 · Làm rõ bằng chứng xưng hô một phần

**#1017 · `57e4ead3`** · [Bằng chứng theo SHA](../feature-film-screenwriting/acceptance.md#g0-after-1010). Chấm riêng [câu hỏi và các ca phải chặn](../verify-story-to-pdf-p0/next-p0.md#g0-behavior-v7). Khi [nối nháp hai chiều với #1014](../verify-story-to-pdf-p0/next-p0.md#g0-v7-cross-sha), kiểm lại thẻ, quyết định và câu khóa. Việc phát lại chưa xác nhận chất lượng nhận xét mới.

Refs #969

Nhánh fix/partial-address-clarification từ dev tại e76494869c8591ab517d1be720eb619b28720d91.
Một PR độc lập khoảng 160 dòng. Giữ issue mở để kiểm chất lượng riêng.

1. Từ backend chạy `python -m pytest -q tests/test_partial_address_clarification.py`.
   Trên nền, dự kiến unsafe_suggestion với lời khuyên chung trên thẻ chứa câu khóa.
2. Chỉ phục hồi khi cả hai đánh giá đều uncertain, lời nói trên thẻ xác minh
   một phần quy ước và góp ý chỉ yêu cầu thể hiện cách xưng hô nói chung.
   Giữ bản gốc. Công bố câu hỏi trung lập, không PASS, không gợi ý sửa.
3. Chạy lại cùng test, các bộ Critic và frontend, phát lại offline với mạng bị chặn.
   Dừng nếu sai nguồn hoặc thay câu kết vẫn qua. Nếu cần, hoàn tác PR và đối chiếu
   bản lưu cùng các ca chặn. Không đổi Semantic Review hay gọi model thật.

## Kiểm chứng

- Trước sửa, 2 ca test_only_a_grounded_question_is_published lỗi unsafe_suggestion,
  17 ca đối chứng qua. Khi thử thêm, 4 ca thẻ tham chiếu bỏ qua lệnh sửa và
  một ca trong bản sửa đầu bỏ qua lệnh lẫn trong nhận xét. Đã chặn cả hai đường.
- Chạy lại cùng 24 ca trên bản xuất của SHA nền, 6 đỏ và 18 xanh. Trên bản sửa
  24 xanh, gồm các ca sai nguồn, đổi người nói, thay lời, thêm đáp và kéo dài kết.
- Phát lại A từ bản lưu với kết nối bị chặn. Khóa planning đã đổi sau PR 8,
  dùng đầu ra cũ để đối chiếu cùng request Critic. Bản gốc từ unsafe_suggestion
  thành một câu hỏi, passed=None và không có chỉ dẫn. Bốn biến thể sửa đoạn kết
  vẫn bị chặn. Phản hồi gốc không đổi. Với B, bộ phận chưa xác lập vẫn chờ duyệt.
- Phạm vi mới chỉ gồm các mẫu yêu cầu chung bằng tiếng Việt, một câu thoại
  đã khóa và một thẻ đủ bằng chứng một phần. Chưa đo độ bao phủ độc lập.
