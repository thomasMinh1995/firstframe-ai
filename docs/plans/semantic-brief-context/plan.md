# PR 13 · Phân biệt tiền đề và hành động trong brief

Refs #801. Nhánh fix/semantic-brief-context từ dev 90901505f56d3a312f472a0490ee04ae39ded2ce sau squash #1029.
Dự kiến 260 dòng. Phạm vi là brief có câu kết khóa và tiền đề ngoài thời gian diễn ra cảnh.

1. cd backend && python -m pytest -q tests/test_semantic_brief_context.py trước và sau sửa. Đỏ khi tuổi và dự định
   ngày mai bị đòi dàn cảnh. Xanh khi đủ nguồn cho hành động thực, điểm cắt và trạng thái.
2. Không bỏ qua mâu thuẫn bối cảnh, chỉ dẫn phải thể hiện, số lần, thứ tự, người nói,
   vị trí hoặc điều kiện trước câu kết. Không suy diễn hành động từ thông tin nền.
3. Phát lại pilot offline, kiểm từng điều kiện R1. Không nhận R1 khi thiếu nguồn cảnh đầu.
   R2 chỉ qua trong đối chứng có vị trí, R3 và R4 vẫn qua. Dừng trước Writer.
4. Kiểm semantic, outline, draft, Critic và frontend. Giữ cờ tắt, không gọi model.
   Nếu PASS sai, có thêm lượt gọi hoặc sửa sai thì dừng, hoàn tác PR và chạy lại đối chứng.

## Kết quả trên 90901505

- Bộ đầu 12 đỏ, 29 xanh trước sửa. Bộ cuối 20 đỏ, 48 xanh trên bản sao
  SHA nền và 68/68 xanh trên ứng viên. Backend liên quan 1877/1877.
  Frontend qua typecheck, lint, 64 bộ test và build.
- Chỉ tách tiền đề về tuổi và việc dọn nhà ngày mai trong các mẫu tiếng Việt
  đã kiểm. Kế hoạch cần có mốc trở lại tối nay và câu kết khóa. Giữ nguyên
  văn bản tác giả, đối chiếu mâu thuẫn kể cả ở nguồn không trích. Dùng v6.
- Phát lại dữ liệu cũ bằng provider giả chặn mạng. R1 tách được tiền đề.
  Câu kết và im lặng đạt khi kiểm riêng. Trạng thái cần nguồn vị trí cảnh đầu.
  Không nhóm nào trong bảy nhóm hành động trước câu kết khớp một câu đơn lẻ
  qua bộ kiểm hiện tại. Không kết luận các hành động đó vắng mặt trong phim.
- R1 và R2 gốc chưa đủ. R2 chỉ đạt khi đổi nguồn phụ trong đối chứng.
  R3 và R4 qua. Toàn lượt dừng trước Writer, không tự thêm dẫn chứng.
  Hai khóa sinh cảnh trùng, khóa duyệt khác. Chưa đo với model thật.
