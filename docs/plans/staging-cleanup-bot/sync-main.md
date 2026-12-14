# Đồng bộ dev sang main và giữ mốc khôi phục

**14/12/2026 · Task 5–6 · Chưa kích hoạt** · [Issue tổng #428](https://github.com/thomasMinh1995/firstframe-ai/issues/428) · [Kế hoạch Maintenance Bot](https://github.com/thomasMinh1995/firstframe-ai/issues/428)

Nên để Bot tự phân tích và chọn đường xử lý. Chỉ cập nhật `main` từ một bản staging được duyệt rõ ràng. Mỗi lần cập nhật thành công phải có **đúng một tag mới** trỏ tới cùng commit. Tách luồng này khỏi lịch dọn để một lần dọn ổ đĩa không thể thay đổi mã nguồn.

## Áp dụng cho FirstFrame hiện tại

[So sánh tại thời điểm đánh giá](https://github.com/thomasMinh1995/firstframe-ai/compare/af52891139dd2e02667d6506620741576155a0e3...5e7d81de774216e933e9002bb080e81ff62b9367) cho thấy `main` ở `af52891`, `dev` ở `5e7d81d`. Cả 205 commit chênh lệch đều ở phía dev. Có 625 tệp thay đổi, gồm workflow, xác thực, lưu trữ SQLite và cấu hình staging. [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49232413562), [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49232413620) và [lần triển khai lại](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49232413626/job/151465617218) đã đạt. Về lịch sử Git, có thể fast-forward. Cần xác nhận lại SHA và kết quả khi thực sự chạy.

Chưa có tag hay GitHub Release. `main` chưa được bảo vệ. Trước lần ghi đầu tiên, bảo vệ nhánh khỏi xóa và force push, giới hạn người cập nhật, và [đặt quy tắc cho tag](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) khớp `sync-*`. Tách quyền tạo khỏi quyền sửa và xóa. Tài khoản đồng bộ chỉ được tạo tag mới. Nếu quy tắc yêu cầu PR hoặc không cho phép ghi trực tiếp, dừng và trình phương án phù hợp, không bỏ qua quy tắc.

## Quyết định theo lịch sử hai nhánh

Lấy đủ lịch sử và tag từ remote. Gọi `M` là SHA đầy đủ của main, `D` là SHA của dev. Dùng `git rev-list --left-right --count M...D` để đếm commit riêng từng bên, xác minh quan hệ tổ tiên và so sánh cây tệp. Không chọn cách merge chỉ theo số dòng thay đổi.

| Riêng main | Riêng dev | Quyết định |
|---:|---:|---|
| 0 | 0 | Đã đồng bộ. Kiểm lại tag nếu có biên nhận cũ, không tạo tag mới |
| 0 | >0 | Nếu có thay đổi nội dung, đề xuất fast-forward đến đúng `D` sau khi duyệt. Nếu hai cây giống nhau, báo chỉ khác lịch sử và chờ quyết định |
| >0 | 0 | Main đang đi trước. Giữ nguyên main, rà phần cần đưa về dev |
| >0 | >0 | Hai nhánh phân kỳ. Liệt kê commit riêng, tệp chồng lấn và xung đột. Dừng ghi kể cả khi Git có thể tự merge |
| Chưa xác định | Chưa xác định | Thiếu lịch sử, không có tổ tiên chung hoặc không đọc được ref. Dừng và báo nguyên nhân |

Khi phân kỳ, chuẩn bị phương án tích hợp có review, giữ các thay đổi riêng của main. Đưa bản đã giải quyết về dev, chạy lại CI và nghiệm thu staging rồi phân tích lại. Squash hoặc cherry-pick có thể sao chép nội dung mà không giữ quan hệ tổ tiên. Nếu vẫn phân kỳ thì cần quyết định riêng về lịch sử, không tự chuyển sang rebase, squash hay ghi đè main.

## Một lần đồng bộ

1. **Xem trước.** Workflow `sync-main.yml` chạy tay trên `dev`, mặc định chỉ đọc. Hiển thị `M`, `D`, diff, tệp nhạy cảm, CI, bằng chứng SHA thật trên staging, tag dự kiến và phương án phục hồi. Job staging bị bỏ qua vì dev đã tiến trước không phải bằng chứng đã triển khai. Thiếu bằng chứng thì dừng.
2. **Duyệt.** Khóa theo repo và nhánh đích. Phê duyệt riêng bộ `M, D, tag`. Dùng môi trường `main-sync` cách ly khỏi GCE. Không cấp quyền Git cho job dọn hoặc quyền SSH cho job đồng bộ. Kiểm lại các ref, kết quả CI, tag và chính sách ngay trước khi ghi. Nếu khác bản đã duyệt, hủy lượt và yêu cầu xem lại.
3. **Đặt tên.** Dùng [tag có chú thích](https://git-scm.com/docs/git-tag) dạng `sync-YYYY.MM.DD.NNN` theo giờ Việt Nam, bắt đầu từ 001 mỗi ngày. Ví dụ `sync-2026.12.14.001` đánh dấu bản **sau** đồng bộ. Ghi SHA cũ, SHA mới, người duyệt và URL lượt chạy. Giữ `vX.Y.Z` cho các bản phát hành sản phẩm sau này. Không triển khai production khi tạo tag.
4. **Cập nhật đồng thời.** Chỉ cho phép fast-forward, không force. Gửi duy nhất ref main và tag mới trong cùng một [giao dịch Git atomic](https://git-scm.com/docs/git-push). Nếu server không hỗ trợ, tag bị trùng hoặc một ref bị từ chối, dừng. Không tách thành hai lần push. Không tự tăng số để lách lỗi trùng tên.
5. **Xác minh.** Đọc lại remote, so `main` và commit mà tag trỏ tới sau khi bóc lớp chú thích với `D`. Lưu biên nhận gồm `M, D, tag`, ID đối tượng tag và kết quả CI. Nếu mất kết nối, tra lại bộ này trước khi chạy lại. Đã khớp thì trả biên nhận cũ, lệch thì báo lỗi để điều tra. Nếu kiểm tra sau ghi thất bại, giữ nguyên dấu vết và báo trạng thái, không tự đưa main lùi lại.

Ưu tiên job ghi ngắn hạn với quyền tối thiểu, không chạy mã ứng dụng trong job có quyền ghi. [GitHub hạn chế kích hoạt workflow từ GITHUB_TOKEN](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow). Nếu cần tự kích hoạt Checks khi cập nhật main, thử GitHub App giới hạn trong FirstFrame. [Kiểm tra quyền với các tệp workflow](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/choosing-permissions-for-a-github-app) và cơ chế duyệt trên repo thử trước khi cấp quyền thật.

## Khi cần lấy lại phiên bản cũ

- **Trước lần đầu** lưu đầy đủ `af52891139dd2e02667d6506620741576155a0e3` nếu đó vẫn là `M`, kèm [bản sao Git ở nơi độc lập](https://docs.github.com/en/repositories/archiving-a-github-repository/backing-up-a-repository). Kiểm thử đọc lại bản sao. Nếu lần đầu cần quay lui, dùng `M` đã ghi trong chú thích. Không tự tạo thêm tag thứ hai cho lần đầu.
- **Lấy lại mã nguồn** bằng cách đối chiếu tag với biên nhận, tạo nhánh khôi phục từ commit đó rồi kiểm tra. Muốn đưa mã cũ trở lại bản ổn định thì tạo commit phục hồi có review trên dev, chạy lại CI và staging, đồng bộ thành phiên bản mới. Không dời tag cũ và không reset main.
- **Khôi phục dịch vụ** cần thêm image hoặc khả năng dựng lại, cấu hình phù hợp, kiểm tra schema và bản sao dữ liệu riêng. Tag không giữ SQLite, tài liệu người dùng ngoài Git, bí mật, image Docker hoặc thay đổi chưa commit. Bot dọn vẫn phải giữ `current` và `previous`. Không giữ mọi image theo tag Git.

## Triển khai #433

Nhánh feature từ `dev@5e7d81de774216e933e9002bb080e81ff62b9367`. Thêm test trước khi sửa, chạy `python3 -m unittest discover -s tests/main_sync -p 'test_preview.py'`. Đỏ khi chưa có quyết định cho cả hai chiều lịch sử. Xanh khi bao phủ các hàng của bảng, mốc đổi ngày, tag trùng và trường hợp không có bằng chứng staging. Dùng repo tạm cùng phản hồi GitHub giả. Kiểm suite, actionlint, frontend, diff và CI của PR trước khi xin phép squash.

Chạy tay **Preview main sync** trên dev. Xem báo cáo trong Actions Summary. PR chỉ chạy test không có quyền ghi. Bản xem trước bắt buộc khớp SHA của lượt push dev mới nhất trong Checks, mobile và Staging. Kiểm tra công việc deploy, bước HTTPS và thông báo `Deployed <SHA>` sau khi đổi `current` trong nhật ký của đúng lần thử. Không in nhật ký. Đây là bằng chứng tại thời điểm triển khai, không kiểm tra trực tiếp VM sau đó. Nhật ký hết hạn, thiếu quyền đọc hay ref đã đổi đều buộc kiểm tra lại.

## Kiểm chứng và lộ trình đề xuất

Sáu kiểm tra trên hai repo Git giả cục bộ đã đạt. Từ chối tag giữ nguyên main, fast-forward giữ đúng SHA, lấy lại được bản cũ chưa có tag, trùng tag không ghi đè, khôi phục được tag đầu trên nhánh riêng sau lần đồng bộ thứ hai, và lịch sử phân kỳ không để lại tag thừa. Đây là kiểm tra cơ chế Git. Quyền trên GitHub, thao tác đồng thời và workflow thực tế chưa được thử.

| Task | Nhánh vào `dev` | Phụ thuộc | Mẫu PR | Dự toán |
|---|---|---|---|---:|
| [#433 · Phân tích hai nhánh](https://github.com/thomasMinh1995/firstframe-ai/issues/433) | `feat/main-sync-preview` | Độc lập với các task dọn | [Task 5](pr-sync-a-body.md) | 390 |
| [#434 · Đồng bộ và tạo tag](https://github.com/thomasMinh1995/firstframe-ai/issues/434) | `feat/main-sync-version` | Sau khi #433 đã squash | [Task 6](https://github.com/thomasMinh1995/firstframe-ai/issues/434) | 470 |

Mỗi task mở PR nháp theo các cổng kiểm chung trong [kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/issues/428), tối đa 499 dòng thêm + xóa. Chỉ dùng repo cách ly để kiểm thử. Merge mã Bot không tự đồng bộ 205 commit vào main và không tạo tag trên FirstFrame.
