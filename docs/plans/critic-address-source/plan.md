# PR 10 · Xác minh cách gọi trên thẻ kết

Refs #969

Nhánh fix/critic-address-source từ dev tại 7268a1e83a5754c2c9e80a769e15a5c41b903af2.
Một PR độc lập khoảng 200 dòng, sau #1017. Giữ issue mở để đánh giá độc lập.

1. Từ backend chạy `python -m pytest -q tests/test_critic_address_source.py`.
   Trước sửa dự kiến A bị invalid_card, B vẫn bị unsafe_suggestion.
2. Chỉ dựng câu hỏi mới cho nhận xét uncertain khi thẻ và lời nói xác minh một phần
   quy ước. Không đổi bản gốc, không cho phép thêm đáp hoặc tự chuyển thành PASS.
3. Chạy lại cùng test, các bộ Critic và frontend. Phát lại A/B bằng provider giả,
   chặn mạng. Dừng nếu sai nguồn vẫn qua, lộ ID hoặc thêm lời đáp. Khi cần,
   revert PR rồi kiểm lại thẻ và câu kết. Không gọi model, không đổi Semantic Review.

## Kết quả ngoại tuyến

Trên nền dev, bộ cuối có 6 ca đỏ và 33 ca xanh. Hai ca đổi người nói hoặc
người nghe cũng đỏ trên bản sửa đầu. Sau khi ràng buộc cả hai vai, 39/39
ca xanh và bộ backend liên quan đạt 892/892 (gồm 39 ca trên). Frontend qua
typecheck, lint, 64 bộ test và build. Phát lại dữ liệu cũ giữ nguyên phản hồi
gốc, A chỉ hỏi lại và B vẫn bị chặn. Prompt mới chưa được đo với model thật.
