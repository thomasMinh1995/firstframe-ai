## Streaming UI 41 · Lựa chọn ở cuối phần mở và chuyển biến trong thân Story plan

Refs #824

Nhánh `fix/stream-story-opening-turn` vào dev `e5943ac779d9fc96d3b6d5fbf75a106a343ad136`. Sau #850 và #851. Dự kiến 270 dòng, tối đa 499. PR nháp, không merge, không triển khai hoặc gọi Vertex. [Ca phát triển sau #851](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8124311604) dùng Vải đầu mùa, 120 giây, hai cảnh. Chỉ có nội dung hiển thị, không có phản hồi thô.

### Nghiệm thu

- Khi tác giả đã xác nhận thay đổi, phần mở chứa cả lựa chọn và hành động chuyển tiếp, phần thân đã mô tả đủ hành động và kết quả nhưng thiếu trường chuyển biến riêng, giữ phần mở đến trước lựa chọn. Chuyển lựa chọn theo lời tác giả vào thân, giữ chi tiết quan sát và đúng một lần diễn biến. Khôi phục hành động đầu cảnh hai trước lời kết theo nguồn. Không thêm câu trả lời.
- Kiểm người, vật, thứ tự, bối cảnh, kết quả, không lặp hay mất chỉ dẫn riêng. Nếu mâu thuẫn, thiếu bằng chứng, phủ định, phần đã khóa hoặc có điểm cắt riêng, giữ cơ chế duyệt. Không thay đề xuất khác hợp lệ. Giữ nguồn, nháp cũ và ngân sách. Không đổi prompt, model, UI hoặc điều kiện tự duyệt.
- RED rồi GREEN với `python -m pytest -q tests/test_stream_story_transition.py tests/test_author_action_sequence.py --tb=short`. Nền dự kiến còn pending_turn với ca đủ chứng cứ. Sau sửa yêu cầu không còn câu hỏi thừa, đánh giá đúng một lần rồi gửi bản đã lưu tới lần lập dàn cảnh đầu tiên. Ca chưa xác nhận không gửi. Kiểm nháp cũ khi thay phiên bản. Chạy `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing*.py tests/test_staging_scene_evidence.py tests/test_*outline*.py`.
- SQLite tạm, dotenv tắt, provider giả, cùng dữ liệu trước và sau, một lần mỗi ca, không có token dịch vụ. Không sử dụng tập xác nhận riêng. Ngưỡng mọi ca đạt. Kết quả kỹ thuật không xác nhận chất lượng Vertex.
- npm ci theo lockfile, `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm Chrome local, 320 và 390 px với mobile. Kiểm draft-tab-sync, draft-live ở 320, 390 và 1280 px, bàn phím, focus, giảm chuyển động và bảo toàn nguồn. Kiểm diff, check_pr, tự review, CI. Giữ #824 mở cho đến khi nghiệm thu chuyển cảnh thật.

### Cách sửa

- Đối chiếu câu cuối phần mở với lựa chọn trong nguồn và hành động đã xuất hiện ở thân. Kiểm cả phần dẫn, kết quả và trạng thái của vật. Chỉ nhận cách chuyển vị trí cụm địa điểm và ghép nguyên nhân với hệ quả đã kiểm. Giữ nguyên văn quan sát của bản kế hoạch, lấy lựa chọn và hành động đầu cảnh kế từ nguồn.
- Kiểm chung vị trí đặt đồ và câu kết với nhánh đã xử lý phần kết. Chỉ thay các phần khi đủ bằng chứng, so trùng với lựa chọn sau khi sắp lại. Trường hợp có người khác, hành động thêm hoặc lặp một phần, thiếu kết quả hay chỉ dẫn cảnh chưa đối chiếu được vẫn cần duyệt.
- Tăng `author_scene_policy` từ 19 lên 20. Các mốc cũ vẫn đọc được và trả `configuration_changed` nếu tiếp tục, không gọi thêm dịch vụ.

### Đối chứng ngoại tuyến

| Bộ ca | Đạt | Trượt | Bị chặn / chưa chạy |
|---|---:|---:|---:|
| Nền e5943ac với 294 ca | 286 | 8 | 0 / 0 |
| Ứng viên cùng 294 ca | 294 | 0 | 0 / 0 |

- RED ban đầu 278/286. Sáu ca sắp lại và ca chạy tự động có xác nhận vẫn phải duyệt, mốc 19 còn tiếp tục được. Lần sửa đầu còn chặn cả câu dẫn nêu mong muốn của mẹ. Sau khi kiểm nguyên văn câu dẫn, đạt 286/286. Thêm 8 ca mâu thuẫn và lặp từng phần, bản trung gian trượt cả 8. Chạy lại bộ mở rộng trên nền sạch và bản cuối như bảng trên, một lượt mỗi bản.
- GREEN kiểm cả trường chuyển biến trống và trùng. Huy phanh và chống chân ở phần mở. Lựa chọn xuống xe, chỉnh quai túi đứng trước hành động dắt xe. Bánh trước lăn thẳng, hai túi nằm yên. Đặt túi và xoa tay trước khi mẹ kéo ghế và nói đúng một lần. Không thêm lời đáp. Kiểm thêm Unicode tổ hợp, đổi người, vật và địa điểm.
- Lượt giả có xác nhận đi qua đúng một đánh giá rồi gửi nguyên bản đã lưu sang dàn cảnh một lần và dừng có chủ ý tại đó. Thiếu xác nhận giữ `pending_turn`, không gửi đánh giá hay dàn cảnh. Cả hai giữ nguồn. Không gọi Vertex, không có trace, token, chi phí hoặc độ trễ dịch vụ để đối chiếu.

### Hồi quy

- Python 3.14.6, 2.260/2.260 ca backend liên quan đạt, đã gồm bộ 294 ca. Node 24, typecheck, lint, 53 bộ kiểm frontend, build và kiểm khoảng trắng đạt. Đã loại thay đổi cấu hình do Next sinh khi build.
- Chrome 159 với SQLite và dữ liệu giả, 62/62 ca mobile và 22/22 ca đồng bộ tab, tiến độ nháp đạt. Phím, tiêu điểm, nguồn và một POST khởi tạo được kiểm trong các ca tương ứng. Khi tạm dừng theo dõi qua hai cảnh giả lập, độ lệch tuyệt đối ở 320, 390 và 1280 px lần lượt là 0,40625 / 0 / 0 px.
- Chưa có bằng chứng Writer thật trên thay đổi này. Chờ duyệt merge vào dev, xác minh bản staging và ngân sách mới trước khi kiểm lại #824.
