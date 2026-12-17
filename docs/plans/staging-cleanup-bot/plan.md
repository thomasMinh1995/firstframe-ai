# FirstFrame Maintenance Bot · Kiểm kê staging

14/12/2026 · [Issue tổng #428](https://github.com/thomasMinh1995/firstframe-ai/issues/428) · [Task 1/6 #429](https://github.com/thomasMinh1995/firstframe-ai/issues/429) · [Mẫu PR](pr-1-body.md)

Feature `feat/staging-cleanup-inventory` → `dev`, từ `origin/dev` tại `5e7d81de774216e933e9002bb080e81ff62b9367`. Dự toán 465 dòng thêm + xóa. Giới hạn 499 dòng tính cả test, workflow và tài liệu.

## Mục tiêu và nghiệm thu

Ổ hệ thống staging từng đầy 100% trong khi ổ dữ liệu chỉ dùng 6%. Cần phát hiện nguy cơ lỗi SCP trước khi gửi gói. Task này chỉ bổ sung kiểm kê `dry-run` bằng Python 3 trong `deploy/staging/cleanup.py` và chạy test trong job Compose. Chưa gắn bước dọn hoặc chặn vào deploy thật.

- Kiểm tra nơi nhận SCP, thư mục release và kho Docker cùng ổ hệ thống, tách biệt với điểm gắn đĩa dữ liệu. Đo byte và inode khả dụng. Không đọc SQLite.
- Cần tối thiểu `max(4 GiB, B + Z + U + 1 GiB)` trống. B là số byte của staging.tar, Z của images.tar.gz, U của luồng docker save trước nén.
- Cảnh báo từ 80% sử dụng. Báo không đủ điều kiện upload khi sử dụng từ 90%, còn dưới 5% inode, thiếu byte hoặc thiếu số đo tin cậy.
- Đối chiếu `current`, `previous`, SHA triển khai, tag, nhãn revision và ID image với container đang chạy hoặc đã dừng. Giữ bản phục hồi, dữ liệu, volume, Caddy và tài nguyên ngoài phạm vi.
- Giải thích từng quyết định giữ, bỏ qua hoặc đề xuất dọn. Thiếu bằng chứng thì không đề xuất xóa. Không thay đổi tài nguyên, không in nội dung cấu hình nhạy cảm hay secret.

## Cách đọc kết quả

Sau khi cài bản đã kiểm duyệt trên staging, tài khoản triển khai có thể chạy `sudo python3 -I /đường/dẫn/cleanup.py --sha <SHA-40> --bytes <B> <Z> <U>` với ba kích thước tính bằng byte. Lệnh chỉ xuất JSON. Mã thoát 0 tương ứng `upload=ready`, 1 là `blocked`, 2 là lỗi đầu vào hoặc sai máy.

`keep` đánh dấu tài nguyên được bảo vệ. `skip` bỏ qua mục không đủ bằng chứng. `review` yêu cầu kiểm tra thêm lịch sử triển khai và tình trạng sử dụng trước khi có thể dọn. Không dùng báo cáo này làm danh sách xóa.

## Kiểm thử và bàn giao

1. Dùng checkout sạch, thư mục tạm và Docker giả cho kiểm kê. Không nạp `.env` của repo. Tắt dotenv và kiểm đích SQLite cách ly cho suite có DB.
2. Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_inventory.py'` ở gốc repo trước và sau sửa. Đỏ khi chưa có báo cáo. Xanh khi phân biệt đúng hai ổ, tính đủ chỗ cho gói lớn, xử lý các biên 80/90%, 4 GiB và 5% inode, giữ an toàn khi thiếu bản dự phòng. Ghi kết quả vào thân PR.
3. Kiểm workflow, chạy toàn bộ test Bot và `bash deploy/staging/smoke.sh` với Docker cách ly. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
4. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Mở PR nháp, tự review và theo dõi CI trên head cuối. Trước squash, kiểm thủ công dung lượng cùng bản dự phòng vì push vào dev có thể kích hoạt staging. Chờ chủ repo xác nhận.

## Ranh giới với các task sau

Mỗi nhánh phụ thuộc bắt đầu sau khi task trước được squash vào dev. Dự toán dưới đây tính cả dòng thêm và xóa.

| Issue | Nhánh | Sau | Phạm vi | Dòng |
|---|---|---|---|---:|
| [#430](https://github.com/thomasMinh1995/firstframe-ai/issues/430) | `feat/staging-cleanup-apply` | #429 | Dọn có khóa và xác minh lại từng mục | 455 |
| [#431](https://github.com/thomasMinh1995/firstframe-ai/issues/431) | `feat/staging-cleanup-deploy` | #430 | Kiểm trước SCP và xử lý sau deploy | 480 |
| [#432](https://github.com/thomasMinh1995/firstframe-ai/issues/432) | `feat/staging-cleanup-actions` | #431 | Lịch và chạy tay trên GitHub Actions | 425 |
| [#433](https://github.com/thomasMinh1995/firstframe-ai/issues/433) | `feat/main-sync-preview` | Độc lập | Phân tích dev và main, chỉ đọc | 390 |
| [#434](https://github.com/thomasMinh1995/firstframe-ai/issues/434) | `feat/main-sync-version` | #433 | Đồng bộ có duyệt và tạo tag | 470 |

## Task 2 · [#430](https://github.com/thomasMinh1995/firstframe-ai/issues/430) · [Mẫu PR](pr-2-body.md)

Feature `feat/staging-cleanup-apply` → `dev` từ `5ed4ff65153871d912e810ce59626c490292bb39`, sau #435. Dự toán 455 dòng. Dùng `python3 -m unittest discover -s deploy/staging/tests -p 'test_apply.py'` trước và sau sửa. Đỏ khi các mục đủ điều kiện vẫn còn nguyên. Xanh khi chỉ dọn đúng mục, lần kế tiếp không dọn thêm, khóa bận và thông tin không khớp đều giữ nguyên tài nguyên. Chạy các cổng kiểm nêu trên, gồm thử Docker trên runner riêng.

- Chỉ áp dụng sau khi kiểm kê và đối chiếu sổ đã xác minh dưới khóa chung. Bảo vệ current, previous, SHA mới, container đã dừng, mount và ít nhất ba phiên bản tốt nếu có, kể cả khi thiếu chỗ (theo #445). Giữ mọi mục cũ chưa biết nguồn gốc.
- Máy thử tạo dữ liệu tạm. Chuyển qua dry-run, apply, chạy lại và off. Không cài đặt trên staging ở bước này. #431 sẽ ghi nhận các lượt và gọi công cụ sau deploy. #432 điều phối lịch.

### Hợp đồng với #431

Thêm `--apply` vào lệnh kiểm kê khi được duyệt. Thư mục `maintenance` dưới gốc staging thuộc root, quyền 0700. Dùng `locked(control)` cho cài đặt, rollback và dọn. Tệp `mode` phải chứa `apply`. Tệp `ledger.json` do `save` ghi, gồm `active` (chỉ cho dọn khi bằng false) và `items` theo đúng tên tệp hoặc thư mục.

Ghi `ended` theo giây Unix, `files` từ `fingerprint`, `status` gồm `closed` khi gói đã đóng hoặc `abandoned` khi đã xác minh bỏ dở. Release dùng `success` sau probe hoặc `failed` sau phục hồi, thêm `sha` và `images` ánh xạ tag sang ID. Khi có mục bị cách ly sau gián đoạn, tắt dọn và kiểm tra thủ công trước khi chạy lại.

## Task 3 · [#431](https://github.com/thomasMinh1995/firstframe-ai/issues/431) · [Mẫu PR](pr-3-body.md)

Feature `feat/staging-cleanup-deploy` → `dev@93b9f5609d3c5b974c0af810d3de177cebbf25ca` sau squash #437. Dự toán 480 dòng kể cả test. Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_deploy.py'` trước và sau sửa. Đỏ khi còn chuyển gói dù thiếu chỗ hoặc nhận nhầm probe. Xanh khi chặn trước SCP, giữ đúng lỗi và chỉ xác nhận SHA đang phục vụ sau HTTPS 200/200/401. Chạy toàn bộ test Bot, các cổng frontend, bash, actionlint, Compose cách ly và CI.

- Giữ điều kiện Checks, mobile và dev. Đo ba kích thước gói, cài công cụ ngoài release qua IAP, giữ khóa và sổ theo run, attempt, SHA. Dừng nếu không đủ chỗ hoặc không xác minh được. Khi dev đã đổi, báo skipped.
- Mô phỏng upload lỗi, mất SSH, hủy, lỗi giải nén, nạp image, probe và rollback. Phân biệt deploy, rollback và cleanup trong báo cáo. Nếu không xác nhận được phục hồi, giữ chỗ để kiểm tra. Thử cả dry-run, apply, off và dữ liệu bí mật giả. Chờ xác nhận riêng trước khi squash.
- Trên VM, tệp `/srv/firstframe-staging/maintenance/mode` do root quản lý. Thiếu tệp thì dry-run. Đặt `off` để dừng dọn, chỉ đặt `apply` khi đã duyệt. Deploy thành công vẫn tiêu thụ đúng gói của lượt đó như trước. Nếu bước cài bị ngắt, kiểm tra sổ, tiến trình, SHA và dịch vụ trước khi xử lý giữ chỗ.

## Task 4 · [#432](https://github.com/thomasMinh1995/firstframe-ai/issues/432) · [Mẫu PR](pr-4-body.md)

Feature `feat/staging-cleanup-actions` → `dev@74e2d980ce5d88ce1ca4246f0dec45760279649f` sau #439 và #438. Dự toán 425 dòng, giới hạn 499. Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_actions.py'` trước và sau sửa. Đỏ khi thiếu lịch, bộ lọc PR hoặc điều phối. Xanh khi chỉ đúng repo và nhánh dev được gọi qua IAP, lượt tay mặc định dry-run, lịch bù một lần, cơ chế tắt và khóa bảo vệ tài nguyên. Chạy suite Bot, kiểm frontend, actionlint, ShellCheck, CI và Compose cách ly.

- Lịch UTC 20:00, 02:00, 08:00 và 14:00. Mốc kiểm đầy đủ là 03:00 giờ Việt Nam. Kiểm sâu khi lỡ lịch, còn việc tồn, dùng từ 80%, còn dưới 4 GiB hoặc dưới 5% inode. Ghi mốc sau khi thành công, không tính lượt tay.
- Dùng đúng công cụ cài trên VM và SHA đang phục vụ. Kiểm tra chế độ VM, khóa dùng chung và sổ deploy. Thử khóa bận, chặn apply, lỗi IAP và kiểm tra báo cáo. Giữ lịch tắt cho tới khi đã thử lượt tay có giám sát và chủ repo xác nhận.

## Sửa lỗi sau triển khai · [#441](https://github.com/thomasMinh1995/firstframe-ai/issues/441) · [Mẫu PR](pr-5-body.md)

Fix `fix/staging-cleanup-report` → `dev@4a049137762ed74336ed6ad52a4eeb1d12e38247` sau #440. Dự toán 180 dòng thêm + xóa, tối đa 499. [Lượt dry-run](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49320706041/job/151767570494) gọi đúng công cụ, sau đó job kết thúc với mã 5. Tái hiện được lỗi khi thông báo tạo khóa SSH đứng trước báo cáo JSON trên stdout. Phản hồi thô của runner đã hủy, không kết luận thêm về nguyên nhân khác.

- Chạy `python3 -m unittest discover -s deploy/staging/tests -p 'test_cleanup_report.py'` trước và sau sửa. Đỏ khi khởi tạo SSH làm hỏng báo cáo. Xanh khi nhận đúng một báo cáo từ VM, khớp yêu cầu và SHA. Từ chối dữ liệu hỏng, trùng, sai phiên bản hoặc lỗi kết nối, giữ kết quả hoãn và cảnh báo. Không ghi phản hồi thô vào log.
- Không sửa công cụ trên VM, quyền job hay điều kiện WIF. Thử trong thư mục riêng với dữ liệu giả. Kiểm lại suite staging, đồng bộ, frontend, actionlint, ShellCheck, git diff và CI. Chờ xác nhận riêng cho merge, quyền cloud và lượt chạy thật.

### Bổ sung kiểm thử nội dung báo cáo cho [PR #442](https://github.com/thomasMinh1995/firstframe-ai/pull/442)

Tiếp tục sửa #441 trên `fix/staging-cleanup-report` từ `8d469b7`. Nhánh đích là `dev@4a04913`. Dự toán 270 dòng thêm và xóa cho toàn PR, tối đa 499.

- Chạy cùng bộ test trên dev, bản trước sửa và bản mới bằng lệnh ở trên. Ở `8d469b7`, 62 ca trả mã 0 dù còn lý do chặn, danh sách kiểm kê sai hoặc kết quả `quick` hay `deferred` mâu thuẫn với nội dung. Lặp từng ca có và không có thông báo SSH. Sau sửa phải nhận mã lỗi và không có dòng trạng thái trong Summary.
- Chỉ chấp nhận `ok` với danh sách lý do chặn trống. Lượt `full` cần ít nhất một mục có trạng thái, tên và lý do hợp lệ. Lượt `quick` theo lịch không cần kiểm kê. Giữ đúng kết quả hoãn do khóa bận và kết quả bị chặn do thiếu dung lượng. Kiểm kết quả và mã thoát trước khi ghi Summary.
- Không đổi công cụ VM, quyền hoặc lịch. Giữ PR nháp trong lúc chạy lại kiểm thử staging, đồng bộ, frontend, actionlint, ShellCheck và CI.

## Ưu tiên 01–04 · Giữ ba phiên bản tốt trên staging · 15/12/2026

Fix `fix/staging-cleanup-retain-three` → `dev` từ `e87e609dcd0a593450fda87d1f57fd4bd1e33877`. [Task 01 · chính sách #445](https://github.com/thomasMinh1995/firstframe-ai/issues/445) và [Task 02 · hồi quy #446](https://github.com/thomasMinh1995/firstframe-ai/issues/446) dùng [chung một PR](pr-6-body.md), dự toán 330 dòng thêm + xóa, tối đa 499. Thuộc [#428](https://github.com/thomasMinh1995/firstframe-ai/issues/428).

- Giữ `current`, `previous` và các bản tốt gần nhất cho đủ tối thiểu ba SHA khác nhau nếu có, kèm hai tag frontend/backend. Xét thứ tự thành công trong sổ và giữ đồng hạng. Bản lỗi, bản trùng SHA và bản thiếu bằng chứng không được thay thế một bản phục hồi còn tốt.
- Xem trước, chạy tay, lịch và hai bước của deploy phải tôn trọng cùng chính sách. Vẫn dọn gói SCP đã đóng và bản hết hạn có đủ bằng chứng. Nếu sau đó còn thiếu byte hoặc inode, dừng trước SCP. Giữ nguyên đĩa dữ liệu, mount, volume, container, SHA đang tới và các mục chưa xác minh.
- Chạy `python3.12 -B -m unittest discover -s deploy/staging/tests -p 'test_retention.py' -v` trước và sau sửa trong checkout cách ly. Đỏ khi bản thứ ba bị chọn, mất thư mục hoặc tag hay bản trùng SHA thay thế một bản tốt. Xanh khi giữ đủ bản, dọn đúng mục, chặn upload thiếu chỗ và chạy lại không xóa thêm. Điều chỉnh hai ca từng yêu cầu giải phóng bản thứ ba, giữ kiểm tra bảo vệ container đã dừng.
- Kiểm toàn bộ suite staging, đồng bộ main, cổng frontend, Bash, actionlint, ShellCheck, giới hạn diff, tự review và CI gồm Docker cách ly. Cần duyệt riêng trước khi squash.
- [Task 03 · bật dọn #447](https://github.com/thomasMinh1995/firstframe-ai/issues/447) chờ bản đã squash được deploy thành công. Kiểm tra SHA, chế độ, sổ rảnh, dung lượng, ba cặp image, dữ liệu, HTTPS và dry-run qua IAP. Chỉ chuyển sang `apply` sau xác nhận riêng. Giám sát, chạy lại để xác minh không xóa thêm và chuyển `off` nếu bất thường.
- [Task 04 · nghiệm thu #448](https://github.com/thomasMinh1995/firstframe-ai/issues/448) chỉ tính ba lượt deploy thật sau khi đã bật. Ghi URL, SHA, kết quả deploy, rollback, dọn, dung lượng, inode, SCP, bản giữ và HTTPS từng lượt. Không đổi WIF, lịch hay `main`.

### Kết quả kiểm thử cách ly cho #445 và #446

- Dùng cùng bộ 10 test trên `cleanup.py` nguyên bản tại `e87e609` và bản sửa. Trước sửa, cả 10 test đều có lỗi, trong đó `test_prepare_blocks_before_scp_even_if_third_would_free_enough` trả 0 thay vì 1 sau khi dọn mất bản thứ ba. Sau sửa đạt 10/10. Bản ghi có thời điểm trong tương lai hoặc tệp thay đổi giữa hai lần kiểm không được thay thế bản tốt cũ.
- Python 3.12, 3.13 và 3.15 đều đạt 59 test staging và 25 test đồng bộ. Một test Docker chạy riêng trên GitHub. Mô phỏng đạt 11 tình huống deploy, 18 lượt gọi CLI, 3.600 tổ hợp điều kiện workflow, ba deploy liên tiếp và một ngày theo đồng hồ giả. Các lượt này không tính cho #448.
- Frontend đạt typecheck, lint, 39 bộ test và build. Bash, actionlint và ShellCheck của trình cài ghép với biến giả đều đạt. `smoke.sh` có cảnh báo SC2034 cho biến vòng lặp đã tồn tại trên dev. Không sửa workflow hoặc shell script.

### Nhật ký bàn giao ngày 15/12/2026

[PR #449](https://github.com/thomasMinh1995/firstframe-ai/pull/449) đã vào dev tại `25be508`. Theo bản ghi vận hành ngày 15/12, sau [#447](https://github.com/thomasMinh1995/firstframe-ai/issues/447), chế độ dọn đi cùng deploy đã được bật trên staging. Lượt kiểm lặp sau đó ghi nhận ba bản tốt `25be508`, `e87e609`, `4a04913` và không còn ứng viên dọn. Đây là số liệu lịch sử. Kiểm lại hiện trạng trước khi ra quyết định vận hành.

### Bằng chứng cho [#448](https://github.com/thomasMinh1995/firstframe-ai/issues/448)

Chỉ tính ba lượt deploy thật có dọn tự động sau 10:04:20 giờ Việt Nam ngày 15/12/2026. Loại lượt cài công cụ, lần chạy tay, chạy thử và mô phỏng. Với từng lượt, lưu liên kết, SHA, kết quả deploy và phục hồi, dung lượng và inode trước SCP và sau deploy, ba bản được giữ, sáu tag, tình trạng dữ liệu và kết quả HTTPS. Kiểm lần lặp không xóa thêm tài nguyên. Việc bật chế độ dọn chưa đủ để đánh dấu nghiệm thu.

### Task 04.1 · [#493](https://github.com/thomasMinh1995/firstframe-ai/issues/493) · [Mẫu PR](pr-7-body.md)

Fix `fix/staging-maintenance-lock-retry` → `dev` sau #448, baseline `31cc0a2efd5b4e7e79e3210fde4bd7a8e7550c98`. Một PR nháp, dự toán 270 dòng thêm và xóa, tối đa 499. [Lượt 9bc6e88](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49825236064/job/153519288683) hết 20 giây chờ khóa cài công cụ trong lúc QA #352 giữ khóa bảo trì.

1. Viết hồi quy trước, chạy `python3 -m unittest discover -s deploy/staging/tests -p test_lock_retry.py`. Đỏ khi deploy bỏ cuộc ngay lúc khóa bận, không kiểm lại dev hoặc không báo hết hạn.
2. Chỉ chờ khi khóa bận trước khi đặt chỗ. Kiểm lại dev mỗi lần thử cách 30 giây trong tối đa 900 giây. Ghi rõ hết hạn, bỏ qua SHA cũ, không thử lại lỗi SSH, sai checksum hay thao tác đã thay đổi sổ. Giữ nguyên WIF, lịch, main và chính sách giữ bản.
3. Xanh khi nhả khóa dẫn đến đúng một lần triển khai, hủy hoặc hết hạn dừng trước SCP, lỗi thật giữ nguyên. Chạy lại cùng lệnh, toàn bộ suite staging, kiểm workflow, bộ kiểm frontend và diff. Tự review và theo dõi CI. Chỉ merge khi chủ repo xác nhận.

#### Bằng chứng trước PR

- Đỏ trên `31cc0a2` với lệnh ở bước 1. `test_busy_then_release` trả 1 ngay, `test_deadline` thiếu báo cáo giới hạn, `test_cancel_during_wait` trả 1 thay vì 130. Hai ca của `test_superseded_while_waiting_or_after_setup` thất bại, một ca gọi cả prepare và finish trên bản cũ. Các lỗi SSH, quyền và checksum đã dừng đúng ngay từ đầu.
- Xanh sau sửa với cùng lệnh, 5/5 trên macOS và Linux. Linux dùng Docker không mạng, Bash 5.2, Python 3.13, flock thật và sha256sum thay cho shasum. Kiểm thêm đầu ra SSH thiếu hoặc lặp. Thời gian giả lập, không kết nối VM.
- `python3 -m unittest discover -s deploy/staging/tests` đạt 64 test, 1 ca Docker dành cho runner GitHub. actionlint 1.7.12, bash -n và ShellCheck đạt cho bước deploy và đoạn setup từ xa. Trong frontend, `npm ci --offline --no-audit --no-fund` theo package-lock và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 40 bộ test. Không nạp dotenv hoặc dùng dữ liệu staging.
- Job có thêm 15 phút để giữ nguyên thời gian cho build và deploy. Phạm vi thử lại dừng ở khâu cài công cụ. Sau khi công cụ sẵn sàng, prepare, SCP, install và finish giữ nguyên cơ chế bảo vệ riêng.

### Task 05 · [#495](https://github.com/thomasMinh1995/firstframe-ai/issues/495) · [Mẫu PR](pr-8-body.md)

Feature `feat/staging-cleanup-systemd-timer` → `dev`, baseline `39eda98a7af91d2be42fa3d032d700be6974f707` sau #494. Một PR nháp, dự toán 360 dòng thêm và xóa, giới hạn 499.

1. Viết test trước và chạy `python3 -m unittest discover -s deploy/staging/tests -p test_timer.py -v`. Đỏ khi thiếu timer, lệnh chạy không qua SSH và bằng chứng về chủ gói SCP của lượt deploy thành công.
2. Dùng systemd trên staging vào 03, 09, 15, 21 giờ Việt Nam, chạy bù sau khi máy tắt. Dùng lại cycle và khóa của QA, kiểm sổ, công cụ đã deploy, phiên bản đang chạy, chủ thư mục SCP và mode. Không lặp dọn cùng mốc, không nâng quyền xóa. Ghi kết quả gọn trong journal. Không sửa WIF, lịch Actions, main hoặc cài mã PR lên VM.
3. Xanh khi đủ 4 mốc, đúng lượt kiểm sâu, bảo vệ ba bản tốt, hoãn nếu bận, từ chối bằng chứng sai và không xóa khi chạy thử. Kiểm bằng cùng lệnh, toàn bộ test staging, systemd-analyze trên Linux, chuỗi frontend và diff. Tự review, theo dõi CI, chỉ squash sau xác nhận. Sau deploy mới kiểm tra và kích hoạt timer. Nghiệm thu 24 giờ thuộc Task 06.

#### Kết quả trước PR

- RED trên `39eda98` trong thư mục cách ly với 8 test, cả 8 đều thất bại vì thiếu unit, lệnh timer, script cài và trường timer trong sổ. Ca thử thêm bản thứ tư từng trả quick dù còn việc tồn. Trên Bash của macOS, script cài ban đầu vẫn chạy khi SHA khác, đã thêm lệnh dừng tường minh.
- GREEN cùng 8 test trên macOS và Docker Debian không mạng. systemd-analyze kiểm unit và 4 mốc. Thử script trong container với sổ giả và daemon-reload mô phỏng, từ chối sai SHA và unit khác nội dung, cài lặp thành công. Bash và ShellCheck đạt. Đọc VM qua IAP xác nhận systemd 255, Python 3.12.3, tra được tài khoản SCP và chưa có timer này. Không chạy mã PR trên VM.
- Bộ staging đạt 72, 1 test Docker dành cho Actions. 25 test đồng bộ đạt. Frontend dùng npm ci theo package-lock, đạt typecheck, lint, 40 bộ test, build và kiểm tra diff. Đã loại các tệp Next.js tự sinh khỏi diff.

#### Tự review [PR nháp #496](https://github.com/thomasMinh1995/firstframe-ai/pull/496)

Tại `323349d`, dry-run chỉ đếm ứng viên nên không thể đối chiếu từng mục trước khi bật. Hai ca kiểm tra thất bại do thiếu candidate_names. Sau sửa, dry-run liệt kê đúng tên mục đủ điều kiện, journal lịch vẫn chỉ ghi số ứng viên và kết quả dọn. Từ chối cài khi VM trả deferred hoặc off. Đạt 9/9 test timer trên macOS và Linux, 73 test staging cục bộ, 1 ca Docker thuộc Actions. Kiểm lại cài lặp, từ chối sai bản và ShellCheck.
