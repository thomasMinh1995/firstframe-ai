# FirstFrame Staging · Khôi phục dung lượng và sửa Maintenance Bot khi deploy lặp cùng SHA

**Ngày lập 24/12/2026** · [#774](https://github.com/thomasMinh1995/firstframe-ai/issues/774) · [Nền dev đã kiểm trên GitHub](https://github.com/thomasMinh1995/firstframe-ai/commit/3f913dccea98dcbe7751962f97370eb2bd9f237b) · `3f913dccea98dcbe7751962f97370eb2bd9f237b`

**Trạng thái** — Đang triển khai theo từng issue. Các PR chỉ nhắm dev và Staging. Không nâng đĩa, không chạm main hay production. Quyền vận hành được duyệt riêng. Số đo và định danh nội bộ nằm trong phụ lục riêng ngoài repo. Xem tiến độ và bằng chứng nghiệm thu tại [#774](https://github.com/thomasMinh1995/firstframe-ai/issues/774).

## Mục tiêu và căn cứ

Khôi phục đủ dung lượng trên phân vùng hệ thống cho gói thực, chặn tăng log lặp và để các lần build cùng SHA hết hạn an toàn. Bảo toàn khả năng rollback và dữ liệu hiện hữu.

| Câu hỏi | Dẫn chứng đối chiếu | Quyết định |
|---|---|---|
| Job dừng ở đâu? | [Lần trước](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51281513209/job/158410914872), [lần bị chặn](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51502316463/job/159164324950) và [thứ tự prepare, SCP](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/.github/workflows/staging.yml#L195-L205) | Kiểm việc tiêu thụ giữa hai job. Gói chưa qua prepare không phải nguồn tăng trên VM. |
| Vì sao có nhiều ảnh cho một SHA? | [Lượt A](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50454962417/job/155681720794) và [lượt B](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50454962417/job/155684579645) của `52d316a`. [Đóng gói theo SHA](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/.github/workflows/staging.yml#L66-L83), [nạp ảnh](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/install.sh#L35-L47) | Tag có thể được gán lại khi build. Đối chiếu từng cặp ID với lịch sử theo release. |
| Vì sao không tự dọn hết? | [Kiểm ID](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L343-L348), [điều kiện thu hồi](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L391-L405) và [vòng gỡ tag](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L422-L456) | A mất liên kết với tag và còn thư mục. B đã rút thư mục nhưng còn tag vì A vẫn tham chiếu SHA. Kiểm chứng cả hai chiều trước khi thay đổi. |
| Điều gì bắt buộc giữ? | [Chính sách vận hành](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/README.md#L69-L91), [#445](https://github.com/thomasMinh1995/firstframe-ai/issues/445), [#448](https://github.com/thomasMinh1995/firstframe-ai/issues/448), [#502](https://github.com/thomasMinh1995/firstframe-ai/issues/502) | Bảo vệ bản đang chạy, bản dự phòng và khả năng khôi phục tối thiểu ba SHA khác nhau khi đủ lịch sử. |

## Thứ tự, người thực hiện và phụ thuộc

| Bước | Issue | Đầu ra bắt buộc | Điều kiện chuyển bước |
|---|---|---|---|
| Vận hành 1 · quản trị Cloud | [#775](https://github.com/thomasMinh1995/firstframe-ai/issues/775) | Chấm dứt lỗi gửi log và metric | Dữ liệu đến đúng đích, hai cửa sổ liên tiếp đạt |
| Vận hành 2 · quản trị Staging | [#776](https://github.com/thomasMinh1995/firstframe-ai/issues/776) | Đủ chỗ trước khi cần cài bot mới | Kiểm kê song song bước 1. Chỉ dọn sau khi kiểm soát nguồn tăng và được duyệt từng nhóm |
| PR 1 · kiểm kê | [#777](https://github.com/thomasMinh1995/firstframe-ai/issues/777) | Báo rõ các lượt trùng SHA và ID | Có thể tái hiện cách ly sớm. Chờ đủ điều kiện vận hành trước khi merge |
| PR 2 · release và tag | [#778](https://github.com/thomasMinh1995/firstframe-ai/issues/778) | Giải quyết vòng chặn, giữ dấu vết ID cũ | Sau khi PR 1 đã squash vào dev |
| PR 3 · ID mất tag | [#779](https://github.com/thomasMinh1995/firstframe-ai/issues/779) | Thu hồi đúng ảnh đủ chứng cứ và thử Docker thật | Sau khi PR 2 đã squash vào dev |
| Nghiệm thu · vận hành và QA | [#774](https://github.com/thomasMinh1995/firstframe-ai/issues/774) | Đối chiếu trước và sau, rollback cách ly, theo dõi 24 giờ | Chỉ khi phiên bản và phạm vi áp dụng đã được duyệt |

Giữ [ngưỡng hiện hành](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L49-L67) ở mọi bước. Dung lượng tối thiểu H = max(4 GiB, B + Z + U + 1 GiB). B là gói staging, Z là tệp ảnh nén, U là luồng Docker trước nén. Đo byte khả dụng của đúng gói. Nếu chưa có kích thước gói, 4 GiB chỉ là sàn sơ bộ. Không cộng ba phép đo SCP, release và Docker trên cùng phân vùng. Cảnh báo khi dùng từ 80%. Dừng khi dùng từ 90%, còn dưới 5% inode, thiếu byte hoặc thiếu bằng chứng.

**Mục tiêu vận hành đề xuất** là còn tối thiểu H + 1 GiB sau dọn để có dư địa. Đánh giá lại sau 24 giờ theo tốc độ tăng thực. Đây là mục tiêu theo dõi, không sửa công thức chặn. Không lấy tổng kích thước ảnh, phần dùng chung, dung lượng journal xuất ra văn bản hoặc số Docker ghi có thể thu hồi làm số byte chắc chắn lấy lại.

## 1. Chấm dứt nguồn log tăng · [#775](https://github.com/thomasMinh1995/firstframe-ai/issues/775)

1. **Đo trước.** Xác nhận đúng dự án, VM, danh tính thực và đích lưu. Dùng cùng cửa sổ 30 phút, ghi lỗi bị từ chối theo từng tín hiệu, byte syslog do agent ghi và tổng byte. Đo journal trên đĩa riêng với lượng nội dung xuất. Theo dõi tệp đổi inode lúc xoay. Lưu trích yếu có giờ và múi giờ, tránh đưa log thô lên GitHub.
2. **Xác định nguyên nhân quyền.** Đối chiếu lỗi của tiến trình với [hướng dẫn Google Cloud](https://docs.cloud.google.com/monitoring/agent/ops-agent/troubleshoot-run-ingest), Policy Troubleshooter, dịch vụ được bật, phạm vi OAuth và chính sách tổ chức. Kiểm riêng quyền gửi log và gửi chuỗi số liệu. Chưa có bằng chứng thì không điều chỉnh quyền khác.
3. **Kiểm soát dữ liệu.** Đối chiếu các nguồn log, bộ lọc, đích, hạn lưu và chi phí. Dừng nếu nội dung người dùng, khóa hoặc cấu hình riêng có thể đi ngoài phạm vi. Xét các workload dùng chung danh tính trước khi đề nghị bổ sung quyền. Chỉ định đúng chủ thể và dự án Staging.
4. **Can thiệp sau duyệt.** Lưu chênh lệch chính sách trước thay đổi. Đối chiếu [vai trò được khuyến nghị](https://docs.cloud.google.com/monitoring/agent/ops-agent/authorization), [Logs Writer](https://docs.cloud.google.com/logging/docs/access-control) và [Monitoring Metric Writer](https://docs.cloud.google.com/monitoring/access-control). Chỉ bổ sung quyền ghi thực sự thiếu, không cấp Owner/Editor, không tạo khóa, không mở rộng quyền cho CI. Thay đổi cần dừng VM hoặc đổi cấu hình thu thập cần quyết định riêng.
5. **Đo sau.** Sau khi quyền có hiệu lực, kiểm T+30 và T+60 phút. Cả hai cửa sổ phải có 0 lỗi từ chối của hai luồng, có log và metric mới của đúng VM, độ trễ nhận bình thường, tốc độ phát sinh log lỗi giảm. Nếu bảng trống, agent dừng hoặc sai đích thì không đạt. Xác nhận lại sau 24 giờ.
6. **Dừng và phục hồi.** Khi gửi sai dữ liệu, sai đích hoặc tăng lỗi, dừng thay đổi, hoàn nguyên đúng phần vừa thêm, tôn trọng cập nhật đồng thời và kiểm tra lại dịch vụ. Giữ số đo để điều tra.

## 2. Phục hồi khoảng trống an toàn · [#776](https://github.com/thomasMinh1995/firstframe-ai/issues/776)

1. Qua kênh được duyệt, xác nhận máy và mount dữ liệu bằng hướng dẫn [chỉ đọc](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/README.md#L54-L68). Đo `df -B1`, `df -i`, `du -x`, kích thước journal, danh sách tệp đã xoay, tệp đã xóa nhưng còn mở, ảnh và container cả chạy lẫn dừng. Đối chiếu [UNIQUE SIZE](https://docs.docker.com/reference/cli/docker/system/df/) với lớp dùng chung. Đo trên cùng thiết bị trước và sau từng nhóm.
2. Ghi nhận khóa, timer, mode, SHA và dấu kiểm công cụ, sổ đang rảnh, pin, cặp ID mỗi bản, probe và các đối tượng phải giữ. Không chạy cùng deploy, rollback, QA hoặc phiên bảo trì khác. Tạm hoãn nếu khóa bận. Dừng khi không xác minh được nguồn, thiết bị, chủ sở hữu hay bản phục hồi.
3. Lập danh sách riêng từng mục với dung lượng, thời hạn lưu, tham chiếu, lý do đủ điều kiện, bản sao và cách thử phục hồi. Bảo toàn bằng chứng cần giữ ngoài phân vùng thiếu chỗ ở đích lưu được phép, kiểm tra đọc lại trước khi xóa. Không dùng đĩa dữ liệu ứng dụng làm nơi tạm.
4. Ưu tiên tệp log đã xoay và [journal lưu trữ](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) đã hết hạn theo chính sách. Tính cả dung lượng tạm nếu nén. Chỉ xử lý từng nhóm đã duyệt và đo lại. Không cắt tệp đang ghi, không xóa journal đang mở, không dùng lệnh dọn Docker hàng loạt, không chỉnh sổ hoặc gỡ thủ công bản dự phòng.
5. Gói cũ ngoài sổ được giữ để xác minh riêng. Tuổi tệp không chứng minh quyền xóa. Nhóm ảnh trùng chờ #777–#779. Nếu không đủ chỗ dù đã xử lý phần được phép, báo số byte thiếu và danh sách còn bị giữ. Không chạy lại deploy để thử, không nâng đĩa và không trông chờ chính PR chưa cài để vượt bước này.
6. Đo lại H, inode, pin, cặp ID, mount, sức khỏe ứng dụng và HTTPS. Nếu thay đổi ngoài dự kiến, dừng, kiểm tra tệp mở và phục hồi bản sao đã thử. Lưu kết quả cho người duyệt phát hành.

## 3. Thiết kế sửa Maintenance Bot

### Tình huống dùng chung

Dùng dữ liệu giả. Lượt A của SHA S có hai tag trỏ đến AF và AB. Lượt B cùng SHA dùng BF và BB. Khi nạp B, tag hiện tại có thể đổi ID. Sau đó có ba SHA khác đủ điều kiện phục hồi. Dựng đúng trạng thái A còn thư mục success, B đã retired và không còn thư mục, hai tag hiện tại khớp B, AF và AB không có tag. Chứng minh lỗi trên nền cũ, ghi lại từng quyết định theo release và vai trò.

**Nguyên tắc.** Không sửa riêng một SHA, không xóa chỉ vì trùng SHA hoặc không còn tag, không bỏ kiểm tra ID. Giữ hợp đồng tag hiện hành. Không tự bỏ qua một lượt cài lại vì [đầu vào build và cấu hình chạy](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/compose.staging.yaml#L1-L57) có thể thay đổi. Khi SHA vẫn được bảo vệ, giữ các cặp liên quan và báo mức chiếm dụng. Thu hồi nhóm khi hết hạn và đủ bằng chứng. Nếu liên tục build lại SHA được giữ, hoãn khi chạm ngưỡng thay vì xóa bản còn bảo vệ.

### PR 1 · [#777](https://github.com/thomasMinh1995/firstframe-ai/issues/777) · [Mẫu thân PR](pr-1-body.md)

`fix/staging-same-sha-inventory` → `dev` · Dự toán cập nhật 450 dòng thêm + xóa, gồm tài liệu và kiểm thử.

Khi triển khai, ca `test_repeat_records_both_builds_without_granting_removal` trả 0/4 dòng trên `3f913dc` và `24c5a72`. Sau sửa, báo cáo có đủ 4 dòng. Mỗi dòng ghi ID của lượt cài và ID hiện hành. Dung lượng theo ID là kích thước logic, có thể trùng giữa các vai trò. Chỉ cộng theo ID riêng khi cần kiểm kê. Đối chiếu byte trống thực tế sau dọn riêng.

- Trong `deploy/staging/cleanup.py`, lập bảng đối chiếu từ sổ đáng tin cậy theo release, SHA, vai trò, tag và ID đầy đủ. Dùng thứ tự, thời điểm và trạng thái để nhận biết lần build. Tương thích sổ cũ không có thứ tự bằng cách giữ mọi trường hợp không phân định được.
- Đối chiếu [ảnh và container](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L100-L155) bằng ID thật kể cả ảnh đã mất tag nhưng còn bằng chứng trong sổ. Kiểm nhãn revision, tag phụ, digest, container dừng, mount và lịch sử. Mục ngoài sổ không trở thành ứng viên.
- Phân biệt cùng ID, thay một vai trò, cả hai thay, bị bảo vệ, trùng có bằng chứng, thay tag không rõ nguồn, đọc Docker lỗi. Dùng tên và lý do an toàn trong trạng thái hiện có. Giữ hợp đồng [báo cáo Actions](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/.github/workflows/staging-cleanup.yml#L75-L115) và [timer](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L801-L810). Không mở rộng quyền xóa hay danh sách candidate.
- **Đỏ → xanh.** Chạy `python3 -B -m unittest discover -s deploy/staging/tests -p 'test_inventory.py'` với ca mới. Trước sửa thiếu mối liên hệ A/B. Sau sửa nhìn thấy đủ hai cặp, lý do đúng, dry-run không thay đổi tài nguyên hoặc sổ. Kiểm thêm `test_cleanup_report.py` và `test_timer.py`.

### PR 2 · [#778](https://github.com/thomasMinh1995/firstframe-ai/issues/778) · [Mẫu thân PR](pr-2-body.md)

`fix/staging-same-sha-retention` → `dev` sau PR 1 · Dự toán 435 dòng thêm + xóa.

- Giữ đường xử lý đang có nếu ID khớp. Với ID thay đổi, chỉ xét ngoại lệ khi nhóm đã hết hạn và có chuỗi chứng cứ đầy đủ từ A sang B, đúng SHA, vai trò, thứ tự, hai ID gốc, hai ID hiện hành và các bản ghi hợp lệ. Sổ ghi retired nhưng mất thư mục B là tình huống cần hỗ trợ. Gặp tag lạ, thiếu chủ sở hữu, thời điểm mâu thuẫn hoặc không phân biệt được thì giữ, ghi lý do.
- Tính lại tập phục hồi theo [chính sách](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L351-L388) trước từng bước. Giữ current, previous, incoming, bản thứ ba và bản đồng hạng. Hai pin cùng SHA chỉ tính một lần và cần đủ hai SHA khác. Nếu chưa đủ ba SHA tốt khác nhóm cần thu hồi, giữ toàn nhóm trùng.
- Dùng một tập điều kiện cho preview và apply dưới khóa. Giữ quy trình kiểm dấu tệp, chủ sở hữu, liên kết, mount, tệp mở, cách ly và kiểm lại. Không thay thế ID đã ghi của A bằng ID mới. Khi không còn thư mục tham chiếu, chỉ xử lý tag hợp lệ khớp chủ sở hữu cuối, không gỡ ID mất tag trong PR 2.
- Xử lý nhánh bỏ ID lệch trong [drop_images](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L422-L456) để không đánh mất dấu vết. Giữ ID chưa hoàn tất có lý do và có thể tiếp tục. Ghi trạng thái nguyên tử. Kiểm tương thích khi quay về bản cũ, dừng apply nếu bản cũ có thể bỏ mất chứng cứ. Không tác động mục ngoài nhóm.
- **Đỏ → xanh.** Chạy `python3 -B -m unittest discover -s deploy/staging/tests -p 'test_retention.py'` và lặp với `test_apply.py`. Trước sửa còn vòng chặn hoặc mất ID sau khi rút release. Sau sửa A chỉ được rút khi đã an toàn, tag B chỉ gỡ đúng lúc, còn dấu vết ID A, lặp an toàn. Giữ nguyên [test từ chối tag đổi không rõ nguồn](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/tests/test_apply.py#L140-L165).

### PR 3 · [#779](https://github.com/thomasMinh1995/firstframe-ai/issues/779) · [Mẫu thân PR](pr-3-body.md)

`fix/staging-same-sha-orphans` → `dev` sau PR 2 · Dự toán 445 dòng thêm + xóa.

- Chỉ xét ID đầy đủ còn được sổ chứng minh của nhóm trùng đã hết hạn. Khử trùng theo ID giữa các lượt và vai trò. Không dùng toàn bộ danh sách ảnh dangling. Không xử lý Caddy, volume, cache, ảnh lạ, gói ngoài sổ hay dữ liệu người dùng.
- Ngay trước mỗi lần gỡ, kiểm lại khóa, mode, trạng thái deploy, pin, tập phục hồi, nhãn revision, tag, digest, mọi chủ sở hữu khác và mọi container. Thiếu dữ liệu, tag xuất hiện, ID đang dùng, mất độc quyền đối với thao tác Docker hoặc Docker trả kết quả mơ hồ thì giữ và báo. Chỉ gỡ theo ID đã kiểm, không ép buộc, không lan tới ảnh cha theo [quy tắc Docker](https://docs.docker.com/reference/cli/docker/image/rm/).
- Ghi ý định trước thao tác và xác minh lại sau thao tác trước khi kết thúc bản ghi. Phân biệt đã mất có bằng chứng với lỗi truy vấn. Không chuyển sang ID mới nếu tên tag thay đổi. Cắt ngang sau từng thao tác phải tiếp tục được hoặc dừng có lý do. Không bỏ bản ghi còn nghĩa vụ xử lý.
- Kiểm dry-run, apply, timer, prepare và finish trên cùng bộ dữ liệu. Lần hai không còn mục đủ điều kiện. Dùng Docker trên runner riêng với ảnh thử cùng SHA thật sự khác ID, có lớp chia sẻ và đối tượng bên ngoài làm đối chứng. Giữ mẫu hiện hành trong `test_apply.py`, thêm ca hồi quy và hướng dẫn xử lý trong `deploy/staging/README.md`.
- **Đỏ → xanh.** Chạy `python3 -B -m unittest discover -s deploy/staging/tests` trước và sau sửa. Trước sửa còn ID A khi cả nhóm đã hết hạn. Sau sửa giải phóng đúng ID, xác minh đủ ba cặp được giữ, rollback cách ly thành công, lần sau rỗng. Phân biệt test Docker bắt buộc trên runner với kết quả bị bỏ qua ở local.

## 4. Ma trận hồi quy bắt buộc

| Tình huống | Kết quả phải chứng minh |
|---|---|
| Hai lần cùng SHA và cùng cặp ID | Tính một SHA. Không xóa ảnh còn dùng, không nhân đôi tác vụ hoặc số byte. |
| A và B khác cả hai ID, chỉ khác một ID, hoặc có từ ba lần build | Đối chiếu từng vai trò. Không kẹt vì tag đã chuyển chủ. ID dùng chung được giữ đến khi mất tham chiếu cuối. |
| A còn thư mục, B đã retired, ba SHA mới hơn được bảo vệ | Khi đủ chứng cứ, A hết hạn, chỉ gỡ tag B sau thư mục cuối. Dọn đúng ID A không tag, giữ ba cặp tốt. Lặp lại không xóa thêm. |
| SHA trùng còn là current, previous, incoming, bản tốt thứ ba hoặc đồng hạng | Giữ nguyên dù thiếu dung lượng. Hai pin cùng SHA không lấn hai bản phục hồi còn lại. |
| Mất ID, sai nhãn, thiếu một vai trò, sổ cũ mơ hồ, tag đổi ngoài quy trình, tệp bị thay hoặc mount lạ | Không tự thu hồi. Nêu rõ lý do và yêu cầu đối chiếu. Không sửa sổ để hợp thức hóa. |
| Container chạy hoặc đã dừng, ảnh được gắn lại tag, tệp mở, mất khóa hoặc mode chuyển off | Kiểm lại ngay trước thao tác. Giữ đối tượng, không tiếp tục khi mất điều kiện. |
| Dừng sau khi rút thư mục, sau tag đầu, sau ID đầu hoặc trước khi ghi sổ | Đối chiếu lại từng hiệu ứng, không gỡ nhầm tag mới. Lần sau hoàn tất an toàn hoặc dừng có lý do. |
| Cài lại cùng SHA thất bại trước và sau nạp ảnh, thay cấu hình, rollback | Không coi cùng SHA là cùng build. Đối chiếu cả hai ID của bản được phục hồi. Nếu lệch, giữ tài nguyên, báo chưa xác minh và chặn dọn. Không sửa luồng cài ngoài phạm vi nếu chưa có đánh giá riêng. |
| Biên H−1 byte, H, ngưỡng gói lớn hơn 4 GiB, 79/80/90% đã dùng, 4/5% inode | Không lách cổng để chạy. So sánh preview, hành vi thực, mã thoát, lý do chặn và SSH gián đoạn. |
| Tài nguyên đối chứng và dữ liệu | Caddy, volume, tệp kiểm chứng giả, cấu hình phục hồi, ảnh khác dự án, log và tệp ngoài sổ không thay đổi. |

## 5. Chuẩn bị từng PR khi được giao triển khai

- Tạo checkout riêng từ dev đã xác minh. Ghi SHA thực vào mẫu, kiểm tra tệp cấu hình tự nạp, tắt dotenv và dùng dữ liệu giả. Không lấy cấu hình đang dùng, không mang sổ hay thông tin vận hành thật vào fixture. Dùng Docker và SQLite cách ly nếu cần.
- Trước sửa, thêm ca hồi quy và lưu lỗi đúng nguyên nhân trên base. Sau sửa, chạy lại cùng ca và kỳ vọng. Nếu test đã xanh, kiểm tra lại phạm vi tái hiện. Không dùng thiếu dependency làm bằng chứng đỏ.
- Chạy `python3 -B -m unittest discover -s deploy/staging/tests` và `bash deploy/staging/smoke.sh` trên môi trường riêng. Đối chiếu các ca inventory, apply, retention, deploy, timer, actions, báo cáo và khóa. Kiểm ShellCheck và actionlint khi thay đổi shell hoặc workflow liên quan.
- Từ `frontend/`, cài theo lockfile bằng `npm ci`, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Tại gốc kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Không chạy thử trên Staging.
- Giới hạn 499 dòng thêm cộng xóa mỗi PR, kể cả test, plan, mẫu và tài liệu. PR 1 dự trù mang các tài liệu chung. Nếu vượt, tách trước khi mở và cập nhật issue cùng mẫu. Không bỏ test an toàn để vừa số dòng.
- Mở nháp vào dev khi được phép. Ghi liên kết ca đỏ và xanh, kết quả Docker, số dòng, rủi ro, cách dừng và hoàn nguyên. Tự review, xử lý nhận xét, chờ đủ review và CI ở đúng head. Chỉ tạo nhánh phụ thuộc sau squash trước đó và xác minh lại dev.

## 6. Trình tự đưa vào vận hành sau khi có phép

1. **Trước mỗi lần merge.** Push dev có thể kích hoạt [Staging](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/.github/workflows/staging.yml#L1-L35). Không merge chỉ để thử. Xác nhận [#776](https://github.com/thomasMinh1995/firstframe-ai/issues/776), kiểm tra kích thước dự kiến và yêu cầu prepare đo lại đúng gói trước SCP. Kiểm trạng thái khóa, sổ, mode, pin, bản dự phòng, mount và dữ liệu. Ghi bằng chứng phiên bản cũ. Chỉ dùng lịch systemd, không mở thêm lịch Actions hay nới quyền WIF.
2. **Giới hạn tác động.** Trước bản mở rộng hành vi dọn, sử dụng chế độ dry-run đã duyệt theo [hướng dẫn](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/README.md#L84-L115). Nếu cài nối tiếp nhiều PR, dự trù thêm dung lượng khi dọn bị tắt. Không cộng dồn nhiều bản chưa dọn khi không bảo đảm H. Xác minh trước từng lần, có thể dừng giữa hai PR. Không cài mã từ nhánh PR lên VM.
3. **Tránh nhầm phiên bản.** Workflow có thể [thay công cụ trước prepare](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/.github/workflows/staging.yml#L147-L171). Timer chỉ được [gắn với bản đã phục vụ ở finish](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/cleanup.py#L640-L645). Nếu deploy bị chặn giữa chừng, đối chiếu SHA, checksum công cụ đang cài và bản timer tin cậy. Dừng khi khác nhau, không sửa tay sổ hoặc ép timer. Phục hồi theo [quy trình đã có](https://github.com/thomasMinh1995/firstframe-ai/blob/3f913dccea98dcbe7751962f97370eb2bd9f237b/deploy/staging/README.md#L115-L152) sau duyệt.
4. **So khớp dự kiến.** Ghi dry-run và lý do giữ của từng mục. Xác nhận ba SHA phục hồi được hoặc giữ toàn bộ khi thiếu lịch sử. Đối chiếu hai vai trò mỗi bản, full ID và mọi tham chiếu. Bất kỳ chênh lệch nào cũng hủy đợt áp dụng để kiểm lại. Không chạy lại cùng SHA trên VM để tạo ca thử.
5. **Áp dụng có giám sát.** Khi được phép, thực hiện một lượt trong phạm vi danh sách đã xác minh. Đo lại byte thực, inode, sổ, pin, ID, mount và sức khỏe. Kiểm `/health` 200, `/` 200 và `/api/auth/me` 401 khi chưa đăng nhập. Kiểm tiếp dry-run và chạy lặp trong phạm vi duyệt. Kỳ vọng không còn ứng viên cũ và không xóa thêm khi đầu vào không đổi.
6. **Dừng và phục hồi.** Sai ID, sai probe, sai mount, sổ dở, tăng lỗi hoặc thiếu chỗ thì dừng apply theo runbook, chờ người đang giữ khóa, bảo toàn chứng cứ. Không dùng việc quay lại mã cũ để giả định ảnh đã xóa được phục hồi. Khôi phục từ bản đã thử và được xác minh tương thích, đối chiếu lại cặp ID, công cụ, sổ, timer, dữ liệu và probe. Nếu không chứng minh được khả năng phục hồi thì không bắt đầu bước xóa.
7. **Theo dõi sau lần thay đổi cuối.** Lấy mốc T0 mới. Kiểm ở T+30 phút, +60 phút, +6 giờ, +12 giờ và +24 giờ. Đối chiếu bốn lượt timer thực tiếp theo lúc 03, 09, 15 và 21 giờ Việt Nam. Không tính lượt deploy, dry-run hay deferred thay cho mốc scheduled. Sau lần can thiệp mới phải có đủ cửa sổ quan sát mới.

## 7. Phiếu nghiệm thu cho [#774](https://github.com/thomasMinh1995/firstframe-ai/issues/774)

| Hạng mục | Bằng chứng phải ghi sau khi thực hiện | Đạt khi |
|---|---|---|
| Ops Agent | Trước và sau, lỗi mỗi tín hiệu, tốc độ log, mẫu mới | 0 lỗi đích trong hai cửa sổ 30 phút và không tái diễn trong 24 giờ, hai luồng hoạt động |
| Dung lượng | Thời điểm, gói, H, byte trống, inode, thay đổi từng nhóm và ngoại lệ | Đạt cổng trước SCP, sau dọn và tại cả bốn mốc. Báo riêng mức dự phòng thực so với mục tiêu |
| Bot | Phiên bản, quyết định preview, apply, retry, lý do giữ và ca Docker thật | Không còn nhóm đã hết hạn đủ điều kiện bị kẹt. Lượt lặp rỗng. Không xóa ngoài danh sách |
| Phục hồi | Kết quả thử cách ly, tập SHA và cặp ID, probe, điểm gắn, dữ liệu | Đủ bản được bảo vệ, phục hồi thành công, không đổi dữ liệu ngoài dự kiến |
| Vận hành | 4/4 mốc timer, các lượt phát hành được phép và sức khỏe dịch vụ | Không có lượt bị chặn, thất bại hoặc bỏ sót trong cửa sổ nghiệm thu |

Ghi ngày giờ, base, head, liên kết kiểm thử và kết quả đã duyệt vào đúng issue. Giữ chứng cứ vận hành nhạy cảm ngoài repo. Chỉ đóng issue tổng khi đủ bằng chứng thực tế. Nếu vẫn thiếu chỗ, báo lại nguyên nhân và mức thiếu. Không tự nâng đĩa.
