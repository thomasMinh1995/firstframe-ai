# Xác minh hành động, Critic và sáu phim · 01–09

Nền dev bbd4a870ad3a87b313ff187c0145b14a6c887962, main 180612ad. Dùng các issue đang mở. Chỉ squash vào dev khi đạt kiểm tra, xác minh lại commit và đợi deploy Staging. Giữ billing tắt, không thay model mặc định hoặc bật cờ.

## PR 1 · 01–06

`fix/verify-performed-actions-and-critic` → dev từ SHA trên. Dự toán 260–430 dòng. [Mô tả](pr-1-body.md). Cùng một phiên bản chính sách cho nháp tự động. Làm từng bước trên dữ liệu tự soạn, không sửa bộ chấm.

| Bước | Phạm vi | Điều kiện đạt |
|---|---|---|
| 01 · #800 #725 | Tách phủ định, giấc mơ, ý chưa chắc và thử không thành khỏi hành động đã làm. | Không cấp PASS ở dàn cảnh hay Writer. Hành động thật sau một lần thử vẫn được nhận. |
| 02 · #725 #801 | Theo vật từ lúc đưa đến lúc buông. Kiểm tên đầy đủ, tên gọi ngắn và vật khác. | Nhấc lại cùng vật bị chặn. Nếu có nhiều ứng viên, yêu cầu kiểm. Không cản cầm vật khác. |
| 03 · #725 #801 | Kiểm tác nhân và đối tượng của trở ngại sau lần thử ở cả thể chủ động và bị động. | Không tính giả định, phủ định, trạng thái đã hết hoặc đảo vai. Giữ đúng phản ứng phủ định sau trở ngại thật. |
| 04 · #356 #648 | Đối chiếu ký tự che sát chữ ở nhận xét và đề xuất với đúng thẻ được dẫn. | Từ chối nội dung ngoài nguồn. Giữ nguyên dấu có căn cứ, không sửa phản hồi thô hoặc gọi lại. |
| 05 · #297 | Kiểm yêu cầu theo nguồn từ brief qua kế hoạch, dàn cảnh, bản viết và lựa chọn PDF. | Không ghi đè bản đã lưu. Đổi chính sách nháp, bản cũ đọc được, không gửi lại khi tiếp tục. Đối chiếu PDF theo đúng phiên bản. |
| 06 · #802 #803 | Kiểm lần sửa duy nhất và ghép cảnh đã xác minh, kể cả khi ứng viên mới làm sai cảnh bên cạnh. | Giữ nguồn, chỉ sửa cảnh sai, kiểm lại điểm nối, dừng nếu sửa vẫn sai. Giữ 12/12 đúng và chặn 32/32 sai của #704. |

Từ backend chạy python -m pytest -q theo lệnh ở mục kiểm PR 1 trước và sau. Trước sửa các phản ví dụ trên phải đỏ đúng nguyên nhân. Sau sửa tất cả xanh. Với 05–06 bổ sung kiểm tích hợp, dùng lại ca đã có và ghi rõ kết quả nền. SQLite tạm, tắt dotenv, mock HTTP. Chạy toàn backend, frontend pnpm typecheck, lint, test, build, mobile 320/390 px, git diff --check và numstat (tối đa 499). Kiểm lại SHA, issue, review và CI.

## PR 2 · 07–09

`docs/verify-six-films-after-action-checks` → dev. Dự toán 70–190 dòng. [Mô tả](pr-2-body.md). Phụ thuộc PR 1, khóa SHA thực sau squash. Chỉ ghi bằng chứng đã lọc. RED/GREEN không áp dụng cho báo cáo đo. Kiểm liên kết, số liệu, frontend, mobile và CI như PR 1.

1. 07 · #356 #648. Kiểm schema, trích dẫn, thẻ chính, quyền tác giả, trạng thái lưu và số lượt bằng transport giả. Xác nhận model thật trong cùng lô 09 sau 08, không chạy lẻ. Phân biệt HTTP, schema, nghĩa và lưu. Chưa xác nhận Vertex bằng kết quả Developer.
2. 08 · #346 #353. Kiểm SHA runtime, image, health, cấu hình, input, prompt, schema, ngân sách và trace. Xác nhận billing tắt và đủ 96 lượt miễn phí khả dụng, không cạnh tranh tác vụ khác. Dry-run 6 đầu vào v1 đã xác minh checksum. Thiếu điều kiện thì không gửi.
3. 09 · #353 #725. Một lô mới 4+2 như [lô trước](../verify-story-to-pdf-p0/staging.md), Gemini Developer gemini-3.5-flash-lite. Mỗi ca một nháp, 180 giây/yêu cầu, tối đa 16 lượt kể cả retry, 96 cả lô, dự toán 150–300 nghìn token. Không dùng Vertex, không mở #367, không sửa tay hay chạy bù. Đối chiếu v1 và v1.1 riêng trên cùng đầu ra. Ghi từng lần gửi, retry, token, thời gian, chi phí có chứng từ và trace, tách lỗi dịch vụ và chưa chạy. Đạt khi 6/6 liền mạch, 58/58 mốc v1, 13/13 điểm dừng, 6 PDF đúng bản và thứ tự khối, 120–180 giây từng phim, không lặp thoại, trace 100%. Giữ issue mở khi chưa đủ.

Dừng nếu sai nguồn, mất trace, thay SHA, gửi không rõ kết quả, lỗi hạn mức hoặc nguy cơ lộ dữ liệu. Không tự lặp yêu cầu. Giữ biên nhận riêng. Nếu phát hiện hồi quy, dừng lô, hoàn tác bằng PR riêng khi được phép, kiểm lại bản nguồn, nháp cũ, số lượt và PDF trước khi tiếp tục.

### Kiểm PR 1 trên máy

- Từ backend chạy python -m pytest -q tests/test_performed_action_evidence.py tests/test_scene_review_anchors.py::test_outline_and_writer_use_the_same_performed_action 'tests/test_author_action_sequence.py::test_incompatible_planning_checkpoint_remains_readable_without_any_new_call[28]'. Đỏ 39/86, sau sửa xanh 86/86. Hai ca ghép xác nhận bản đầu đã từng lọt mà không vào lượt sửa. Với chính sách 29, bản 28 đọc được và khi tiếp tục trả 409 trước khi gọi model.
- Python 3.13, pytest -n 4 --dist=worksteal. 11.100 đạt, một bỏ qua, bảy cảnh báo tuần tự hóa trong test_short_film_ending. Node 26, pnpm 11, Chrome 159. Typecheck, lint, test, build và 62/62 ca mobile đạt. Không nạp dotenv.
- Phát lại ngoại tuyến #704 giữ 12/12 đúng, chặn 32/32 sai. Bốn bộ trong [bảng gốc](../verify-story-to-pdf-p0/replay.md) không đổi số cảnh bị chặn nhầm / lọt / chưa xác minh. #813 là 2/1/0, #827 là 2/0/2, #852 là 1/1/0 và sau #854 là 0/3/3. Chỉ kiểm điểm dừng trên bản chụp. Không dùng ca kín để chỉnh luật, chưa kết luận chất lượng lô mới.
