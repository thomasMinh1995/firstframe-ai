# P0 04 · Phát lại trước Writer

Nền dev `1a321d95f22f5785fc7d6e0c5a1655405769cc00` sau #866 và #852. So sánh chính sách 27 và 28 trên cùng dữ liệu. Không gọi provider, không dùng phán quyết từ mô hình mới.

Mỗi bộ có sáu phim, 13 cảnh. Lấy bản đề xuất có nhãn, hoặc bản cuối bị chặn có nhãn khi chưa có đề xuất. Đưa từng cảnh và bối cảnh đã lưu vào `outline_cut_problem` với `target` tương ứng. Cảnh có bất kỳ mốc trượt được tính là trượt. Nếu không có mốc trượt nhưng còn mốc chưa xác minh, tách riêng. Đây là kiểm điểm dừng, không phải phát lại cả pipeline hay chấm phim mới.

| Bộ | Cảnh đạt bị giữ lại, trước → sau | Cảnh trượt được qua, trước → sau | Chưa xác minh |
|---|---:|---:|---:|
| #813 | 2 → 2 | 1 → 1 | 0 |
| #827 | 1 → 2 | 0 → 0 | 2 |
| #852 | 1 → 1 | 3 → 1 | 0 |
| Sau #854 | 2 → 0 | 3 → 3 | 3 |

- #704 giữ đúng 12/12, chặn 32/32 biến thể sai.
- #827 có thêm một cảnh đạt về nội dung nhưng chữ đã hỏng ở dàn cảnh. Tính cả lần dừng này trong bảng. Đó là bước kiểm văn bản, chưa qua font PDF.
- #852 còn một tham chiếu vật cần xác minh. Hai cảnh trượt nay dừng do chữ bất thường và nhấc vật hai lần. Dừng vì chữ không có nghĩa đã nhận ra mọi lỗi hành động. Mốc còn lọt đòi hỏi một hành động đồng thời không nêu rõ trong brief, cần đối chiếu v1.1. Không thêm luật dựa trên đáp án.
- Bộ sau #854 còn ba cảnh trượt lọt qua. Cần tiếp tục kiểm mức rõ ràng của hành động, trạng thái vật và trao đổi trước động tác chung. Chưa đóng #725.
- Dấu hiệu chữ bất thường chỉ dùng để yêu cầu kiểm tra. Không thay trực tiếp nội dung tác giả. Dùng lại lượt sửa hiện có, vẫn sai thì dừng. Không đổi bộ golden, giới hạn gọi hay điều kiện xuất PDF.

Kiểm lại bằng `python -m pytest -q tests/test_outline_integrity.py tests/test_linked_motion.py tests/test_print_review.py` trong môi trường backend cách ly. Dữ liệu thực và bản chụp đối chiếu nằm ngoài Git.
