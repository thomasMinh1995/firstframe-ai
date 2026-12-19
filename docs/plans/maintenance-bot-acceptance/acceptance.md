# FirstFrame Maintenance Bot · Nghiệm thu ngày 18/12/2026

[Issue tổng #428](https://github.com/thomasMinh1995/firstframe-ai/issues/428) · [Vận hành staging](../../../deploy/staging/README.md) · [Đồng bộ và phục hồi Git](../staging-cleanup-bot/sync-main.md)

**Đạt các tiêu chí của #428.** Staging dọn theo deploy và theo lịch systemd. Chỉ chủ repo mới duyệt được một lượt đồng bộ mã nguồn. Quyền ghi đã được thu hồi sau giao dịch. Các số đo bên dưới là kết quả tại từng mốc, theo giờ Việt Nam.

## Phạm vi và bằng chứng

| Hạng mục | Tiêu chí đã kiểm | Hồ sơ |
|---|---|---|
| Nền tảng | Kiểm kê, dọn và chặn SCP, workflow dọn độc lập, preview và đồng bộ có duyệt | [#429](https://github.com/thomasMinh1995/firstframe-ai/issues/429), [#430](https://github.com/thomasMinh1995/firstframe-ai/issues/430), [#431](https://github.com/thomasMinh1995/firstframe-ai/issues/431), [#432](https://github.com/thomasMinh1995/firstframe-ai/issues/432), [#433](https://github.com/thomasMinh1995/firstframe-ai/issues/433), [#434](https://github.com/thomasMinh1995/firstframe-ai/issues/434) |
| 01–02 | Bảo vệ ít nhất ba SHA tốt khi có đủ lịch sử, kể cả khi thiếu chỗ. Kiểm thử các trường hợp thiếu bằng chứng và chạy lặp | [#445](https://github.com/thomasMinh1995/firstframe-ai/issues/445), [#446](https://github.com/thomasMinh1995/firstframe-ai/issues/446), [PR #449](https://github.com/thomasMinh1995/firstframe-ai/pull/449) |
| 03–04 | Dry-run trước khi bật dọn, giám sát lượt đầu và đối chiếu ba deploy thật | [#447](https://github.com/thomasMinh1995/firstframe-ai/issues/447), [#448](https://github.com/thomasMinh1995/firstframe-ai/issues/448) |
| 04.1 | Chỉ chờ lại khi khóa bảo trì bận, dừng nếu dev đổi SHA | [#493](https://github.com/thomasMinh1995/firstframe-ai/issues/493), [PR #494](https://github.com/thomasMinh1995/firstframe-ai/pull/494) |
| 05–06 | Một lịch chạy trên VM, đối chiếu 24 giờ và diễn tập dừng Bot | [#495](https://github.com/thomasMinh1995/firstframe-ai/issues/495), [PR #496](https://github.com/thomasMinh1995/firstframe-ai/pull/496), [#502](https://github.com/thomasMinh1995/firstframe-ai/issues/502) |
| 07–08 | Bốn ruleset, preview chỉ đọc và đối chiếu commit đã triển khai | [#497](https://github.com/thomasMinh1995/firstframe-ai/issues/497), [#503](https://github.com/thomasMinh1995/firstframe-ai/issues/503) |
| 09 | Bản sao riêng, xác nhận theo từng bộ SHA và tag, kiểm tra CI và phục hồi | [#504](https://github.com/thomasMinh1995/firstframe-ai/issues/504), [#507](https://github.com/thomasMinh1995/firstframe-ai/issues/507), [#513](https://github.com/thomasMinh1995/firstframe-ai/issues/513) |

## Dọn theo deploy

Sau [lượt dry-run tại 25be508](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49449495855/job/152219695651), chủ repo duyệt bật `apply` trên VM ngày 15/12. Lượt giám sát đầu chỉ thu hồi thư mục và hai tag Docker của `74e2d98`. Dung lượng trống tăng từ 6,01 lên 7,13 GiB. Chạy lặp xóa 0 mục. Đã đối chiếu điểm gắn Persistent Disk, định danh tệp, volume, container và sáu tag giữ lại. Một kết nối HTTPS ngoài VM hết thời gian chờ, ba lần kiểm tra tiếp theo đều đạt.

Ba lượt sau kích hoạt có `deploy=success`, `install_rc=0`, `rollback=none` và HTTPS 200/200/401. Cả bước trước SCP và bước cuối ở từng lượt đều ghi `cleanup=success mode=apply`. Mỗi hàng dưới đây ghi dung lượng trống trên cùng phân vùng hệ thống, không cộng các đường dẫn lại.

| Job deploy | GiB trước SCP → sau dọn | SHA giữ lại theo thứ tự hiện tại, dự phòng, bản thứ ba | Release và hai tag đã dọn |
|---|---:|---|---|
| [1b3e9c6](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49462144759/job/152262136904) | 7,106 → 7,106 | `1b3e9c6`, `25be508`, `e87e609` | `4a04913` |
| [afca2e3](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49465524656/job/152273399608) | 7,102 → 7,102 | `afca2e3`, `1b3e9c6`, `25be508` | `e87e609` |
| [2e544e9 · lần 2](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49467102688/job/152279874677) | 7,100 → 7,099 | `2e544e9`, `afca2e3`, `1b3e9c6` | `25be508` |

Mỗi lượt giữ ba thư mục và sáu tag, không còn gói SCP. Các lần kiểm tra trước SCP của lượt 2, lượt 3 và [lượt 99277cf](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49468710804/job/152284008972) đều có `removed=[]`. Số inode và danh sách cụ thể có tại [#448](https://github.com/thomasMinh1995/firstframe-ai/issues/448). Lần chạy đầu của `2e544e9` dừng trước deploy nên không được tính.

Sự cố riêng tại [9bc6e88](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49825236064/job/153519288683) xảy ra trước SCP vì QA đang giữ khóa. [Bản kế tiếp](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49835372440/job/153555115357) đã triển khai được. Sau [#493](https://github.com/thomasMinh1995/firstframe-ai/issues/493), runner chỉ thử lại bước lấy khóa khi VM báo bận, mỗi 30 giây trong tối đa 15 phút.

## Lịch 24 giờ

Đối chiếu journal và sổ từ 12:09:14 ngày 17/12 đến 12:09:14 ngày 18/12, xác nhận lại lúc 12:23:38 theo [#502](https://github.com/thomasMinh1995/firstframe-ai/issues/502). Chỉ tính lượt hẹn giờ. Không tính lượt deploy và dry-run.

| Mốc | SHA | Độ sâu | GiB trống | Kết quả |
|---|---|---|---:|---|
| 17/12 15:00 | `3b55e10` | full | 6,458 | ok |
| 17/12 21:00 | `67c48cb` | quick | 6,377 | ok |
| 18/12 03:00 | `a609dbe` | full | 6,044 | ok |
| 18/12 09:00 | `a609dbe` | quick | 5,986 | ok |

Đạt 4/4 mốc trong chế độ `apply`, không trùng hay hoãn. Không có ứng viên nên timer xóa 0 mục. Lúc đối chiếu cuối, ba bản tốt và sáu tag còn đủ, hai container khớp bản phục vụ, dữ liệu gắn trên đĩa riêng. Đã thử `off`, dừng và bật lại timer trong môi trường cách ly.

## Sự cố được kiểm thử cách ly

| Ca thử | Điều kiện đạt | Mã kiểm thử |
|---|---|---|
| Mất SSH, SCP dở dang, gói đổi nội dung | Chặn lượt không khớp, yêu cầu bằng chứng lượt trước đã kết thúc. Không cài gói sai checksum | [test_deploy.py](../../../deploy/staging/tests/test_deploy.py) |
| Thiếu dung lượng, inode hoặc bản tốt | Chặn trước SCP dù xóa bản thứ ba có thể giải phóng đủ chỗ | [test_retention.py](../../../deploy/staging/tests/test_retention.py) |
| Lỗi cài, probe hoặc rollback | Giữ mã lỗi, khôi phục bản trước khi có thể. Nếu rollback lỗi thì giữ trạng thái để điều tra. Lỗi dọn cuối lượt không đảo kết quả cài thành công | [test_deploy.py](../../../deploy/staging/tests/test_deploy.py) |
| Container đã dừng, mount, liên kết và tệp thay đổi | Từ chối dọn khi tài nguyên đang được tham chiếu hoặc không còn khớp | [test_apply.py](../../../deploy/staging/tests/test_apply.py) |
| Trùng lịch, lỗi khóa và đổi SHA | Tôn trọng mốc đã hoàn tất, giới hạn chờ khóa và bỏ qua SHA cũ | [test_timer.py](../../../deploy/staging/tests/test_timer.py), [test_lock_retry.py](../../../deploy/staging/tests/test_lock_retry.py) |
| Git mất phản hồi, dev dịch chuyển hoặc thiếu atomic | Xác minh biên nhận, không tách giao dịch hay ghi đè tag | [test_publish.py](../../../tests/main_sync/test_publish.py) |

Khi bàn giao, bộ staging chạy 74 ca cục bộ. 73 ca đạt và một ca dành cho Docker trên runner GitHub được tách sang job `compose`. Cả 42 ca của bộ đồng bộ đã đạt. Các kết quả trên dùng dữ liệu thử, không cố tình gây lỗi trên staging.

## Đồng bộ và diễn tập phục hồi

[Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50273633562), [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50273633530), [deploy staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50273633538) và [preview](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50276251910) cùng xác nhận `180612a`. Khi dev thay đổi, bộ đã duyệt trước đó bị loại. Chủ repo xác nhận lại đúng bộ sau.

| Dữ kiện của [lượt 50277348864](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50277348864) | Giá trị |
|---|---|
| Main cũ | `87a6c77963f133f4be861d7212020f3862fd0529` |
| Main sau fast-forward 293 commit, cũng là dev đã duyệt | `180612ad270b23ba7fbde9b9127646e7fa4bdf8e` |
| Tag có chú thích | [sync-2026.12.18.001](https://github.com/thomasMinh1995/firstframe-ai/tree/sync-2026.12.18.001) |
| ID đối tượng tag | `ea11d62488c0d289e7a19289d521bd92bba1c495` |
| SHA-256 của bundle trước đồng bộ | `e6b675ddc9f2257d69029d27365952be3350116a84bf9857f9af22b4b72d8c2c` |
| SHA-256 của [ZIP biên nhận](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50277348864/artifacts/17218465529) | `3d42c2f995dd4efa787e0ba1aa84cf645a39b6c7f0db51c319ad4c25f3895294` |

Đã xác minh đúng một giao dịch gồm main và một tag, lưu biên nhận độc lập và đối chiếu chú thích. [Checks trên main](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50277656190) đạt cả ba job. Không có deploy production. Đã thu hồi token, kiểm lại nhận HTTP 401, gỡ secret tạm, cờ ghi và hai ngoại lệ. Cả bốn quy tắc bảo vệ còn hoạt động, không có ngoại lệ. Lịch dọn không có quyền ghi Git.

Đã tải lại bundle từ Google Cloud, so từng byte và xác thực mã băm. Hai kho trống riêng biệt, không mượn object, đều qua `git fsck --full --strict` và khớp cây tệp. Kết quả chỉ xác nhận khả năng lấy lại mã nguồn.

| Nguồn phục hồi | Commit | Số commit | Số tệp | Cây Git |
|---|---|---:|---:|---|
| Bundle độc lập | `87a6c77` | 143 | 1.797 | `34b3dfc746142fc3b04d14dffb675a6699456218` |
| Tag sau đồng bộ | `180612a` | 436 | 2.501 | `cfc6c0220e78c8fdb6e157aab82630a53596ffe4` |
