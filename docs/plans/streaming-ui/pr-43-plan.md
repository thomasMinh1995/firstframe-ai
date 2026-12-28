## Streaming UI 43 · Đối chiếu hành động và lựa chọn trong Story plan có mệnh đề mục đích

Refs #824

Nhánh `fix/stream-purpose-choice` vào dev `08497635ec73052d942c9a3ace92e3481d769089`. Dựa trên [nghiệm thu sau #853](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8125070382). PR 42 và 43 độc lập, dự kiến 275 dòng cho PR này, tối đa 499. Giữ nháp, chưa merge, không deploy, không gọi Vertex.

### Nghiệm thu và cách kiểm

- Dùng Vải đầu mùa 120 giây, hai cảnh theo phần hiển thị. Câu mở có sự kiện xảy ra trước mục đích. Phần thân diễn đạt quyết định. Chỉ lấy hành động, chuyển biến và kết quả đã xác nhận trong nguồn khi người, hành động, vật, bối cảnh và thứ tự nhất quán. Giữ nội dung riêng và kết thúc đúng điểm cắt, không thêm lời. Không lấy ý định làm bằng chứng. Có nghi vấn, phủ định, xung đột, trùng, khóa hoặc thiếu căn cứ thì tiếp tục chờ duyệt. Không thay đề xuất hợp lệ. Bảo toàn nháp cũ. Không đổi prompt, model, quota hay điều kiện duyệt.
- RED dự kiến chờ duyệt cả ca xác nhận với `python -m pytest -q tests/test_stream_story_transition.py tests/test_author_action_sequence.py --tb=short`. GREEN cùng đầu vào phải đúng từng phần, lượt giả qua một lần đánh giá, gửi đúng bản lưu tới dàn cảnh. Ca chưa xác nhận dừng trước bước đó. Hồi quy `python -m pytest -q tests/test_author*.py tests/test_draft*.py tests/test_*story*.py tests/test_*cut*.py tests/test_*plan*.py tests/test_performed_action_order.py tests/test_work_prerequisites.py tests/test_stream_closing*.py tests/test_staging_scene_evidence.py tests/test_*outline*.py`. Bộ phát triển xác định, một lần mỗi ca trên mỗi bản đối chiếu, ngưỡng tất cả đạt. Không dùng tập xác nhận riêng. Không đo chất lượng model bằng fixture.
- Cách ly SQLite tạm, dotenv tắt, provider giả, không có cuộc gọi AI thật. Cài npm ci theo lockfile rồi `cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chrome giảm chuyển động với draft-tab-sync và draft-live, kiểm mobile 320 và 390 px, diff, check_pr, tự review và CI. Cần nghiệm thu chuyển cảnh thật riêng để đóng #824.

### Cách sửa

- Đối chiếu phần hành động đứng trước cụm chỉ mục đích. Chỉ dùng thông tin mong muốn trong nguồn để kiểm món đồ và người nhận. Kiểm cả tác nhân, địa điểm, vật mang theo, nguyên nhân sự cố, hướng lệch và hành động dừng.
- Cho phép cách kể quyết định nếu từng thao tác theo đúng thứ tự đã có trong nguồn. Chính tác giả phải xác nhận cả hành động đầu, lựa chọn đã thực hiện, chuyển biến và kết quả. Giữ lời mô tả của bản kế hoạch, lấy chuyển biến và hành động ngay trước lời kết từ nguồn. Dùng lại các điều kiện chống trùng, ranh giới cảnh và điểm cắt. Chỉ nhận những cách diễn đạt đã kiểm bằng quy tắc tiếng Việt. Biến thể ngoài phạm vi vẫn cần duyệt.
- Tăng `author_scene_policy` từ 21 lên 22 trên nền mới sau #854. Nháp theo chính sách cũ vẫn đọc được. Khi cấu hình đã khác, yêu cầu tiếp tục trả về `configuration_changed`, không gọi thêm dịch vụ.

### Đối chứng ban đầu trước #854

| Phiên bản | Đạt | Trượt | Bị chặn / chưa chạy |
|---|---:|---:|---:|
| Nền 0849763 cùng bộ mở rộng | 341 | 23 | 0 / 0 |
| Bản sửa | 364 | 0 | 0 / 0 |

- RED đầu tiên 21/360 ca trượt. Khi mở rộng kiểm tra, bản trung gian còn chặn mở bài đã có sự kiện riêng, chưa nhận cách tách địa điểm bằng dấu phẩy và có thể ghép thêm một người vào lúc dừng. Đã kiểm lại cùng 364 ca trên nền sạch và bản sửa. Các ca đỏ trên nền gồm 21 ca ghép, lượt tự động đủ bằng chứng và mốc phiên bản 20.
- GREEN với `test_purpose_and_decision_preserve_prose_and_require_a_performed_change` và các ca xung đột. Khi trường chuyển biến vắng hoặc lặp phần thân, giữ nguyên phần mở và lựa chọn, khôi phục đúng một lần dắt xe, bánh lăn thẳng, hai túi nằm yên, hành động vào bếp, đặt túi và xoa tay trước lời mẹ. Không thêm câu trả lời. Kiểm cả Unicode tổ hợp, người và vật khác.
- Kiểm một lượt giả đủ chứng cứ, đúng một lần đánh giá rồi chuyển bản đã lưu tới yêu cầu dàn cảnh đầu tiên và dừng có chủ ý. Khi chưa xác nhận, giữ `pending_turn`, không gửi đánh giá hay dàn cảnh. Nguồn không đổi. Không có request Vertex, trace, token, chi phí hay độ trễ dịch vụ để đối chiếu.
- 2.330/2.330 ca backend liên quan đạt, gồm 364 ca trên. Python 3.14.6, Node 24, typecheck, lint, 53 bộ frontend và build đạt.
- Chrome 159 giảm chuyển động, 22/22 ca đồng bộ và luồng nháp đạt trên nhánh. Khi tạm dừng qua hai cảnh giả lập, độ lệch tuyệt đối tối đa 0,40625 px. Đã kiểm mobile 62/62 trên giao diện không đổi của PR này. Đã loại hai tệp cấu hình do Next sinh. Kiểm ghép tạm với PR 42 đạt 364/364 ca backend tập trung.
- Giữ #824 mở. Phép thử kết thúc ở yêu cầu dàn cảnh đầu tiên. Chưa kiểm chuyển cảnh Writer thật trên staging.

### Đồng bộ với #854 trước khi squash

- Nền 6d42223502a6a82f7e75bbe221d0dde19cfbe529 đã dùng chính sách 21 để xác minh chuyển động. Nếu giữ mốc 21 cho quy tắc quyết định, nháp tạo sau #854 có thể tiếp tục dưới quy tắc khác. Bổ sung phiên bản 21 vào kiểm tra nháp cũ. Không thay đổi các ca trước.
- Chạy hai tệp pytest trên với bộ ca mở rộng, nền trượt 23/365, gồm ca phiên bản 21. Trước khi sửa, nhánh đã tích hợp #854 cũng trượt đúng ca này trong nhóm 15 ca cấu hình cũ. Sau khi tăng lên 22, đạt 365/365. Nháp 21 vẫn đọc được, thao tác tiếp tục trả 409 và số yêu cầu tới provider không đổi.
- Chạy lại hồi quy trên, thêm `tests/test_linked_motion.py`, đạt 2.411/2.411 ca. Chuỗi frontend đạt 53 bộ kiểm, build thành công, mobile 62/62. Ghép cục bộ với #856 trên nền mới đạt 26/26 ca trình duyệt. Không dùng Vertex cho các đối chứng này.
