# Staging trên Compute Engine

Workflow `Staging` kiểm Compose bằng TLS và SQLite cách ly. Job deploy chạy cho SHA trên `dev` khi `Checks` và `Screenplay mobile browser tests` đã xanh trên SHA đó. Image frontend chứa cấu hình Firebase Web của staging từ lúc build.

## Chuẩn bị VM và đĩa

- Dùng project GCP riêng có billing và một VM Ubuntu x86-64. Có thể bắt đầu bằng e2-small tại Singapore. Cài [Docker Engine và Compose](https://docs.docker.com/engine/install/ubuntu/).
- Trỏ hostname staging về IP công cộng của VM. Cho phép TCP 80/443 để Caddy cấp và phục vụ HTTPS. Dùng [IAP TCP forwarding](https://docs.cloud.google.com/iap/docs/using-tcp-forwarding) và OS Login cho SSH.
- Gắn Persistent Disk vào `/srv/firstframe-staging/data` và cấu hình tự mount khi boot. Dùng UUID của đĩa staging trong `/etc/fstab`. Tạo thư mục dữ liệu bên trong đĩa với UID/GID của backend.

```sh
mountpoint -q /srv/firstframe-staging/data &&
  sudo install -d -o 10001 -g 10001 -m 0750 /srv/firstframe-staging/data/backend
```

- Dùng service account của VM làm [Application Default Credentials](https://firebase.google.com/docs/admin/setup) và cấp quyền đọc Firebase Authentication trên project Auth của staging. Cấu hình access scopes theo hướng dẫn Firebase Admin cho Compute Engine. Backend dùng quyền này để kiểm tra Firebase ID token và trạng thái thu hồi.
- Bật Google provider và thêm hostname vào Authorized domains trong Firebase project dùng cho staging. Lấy cấu hình Web App của cùng project cho frontend. [Checklist Google Login](../../docs/setup/google-login-release.md)

## Bật deploy từ dev

Tạo GitHub Environment `staging` cho nhánh `dev`. Thiết lập [Workload Identity Federation](https://github.com/google-github-actions/auth#workload-identity-federation-through-a-service-account) cho repo này, với điều kiện repository `thomasMinh1995/firstframe-ai`, ref `refs/heads/dev` và subject `repo:thomasMinh1995/firstframe-ai:environment:staging`. Tài khoản deploy cần tra cứu VM, kết nối IAP và OS Login admin để cài bản Compose qua `sudo`. Cấp các quyền trong project staging theo phạm vi VM và dùng tài khoản riêng cho ADC của ứng dụng.

| Variables của Environment `staging` | Giá trị |
| --- | --- |
| `GCE_PROJECT`, `GCE_ZONE`, `GCE_VM` | Project ID, zone và tên VM staging |
| `GCE_WIF_PROVIDER`, `GCE_DEPLOY_SERVICE_ACCOUNT` | Tên resource của provider và email tài khoản deploy |
| `STAGING_HOST` | Hostname DNS đã trỏ tới VM, dạng `staging.example.com` |
| `STAGING_SCREENPLAY_IMPORT` | Đặt `true` để bật Nhập kịch bản cho người dùng đã đăng nhập trên staging. Mặc định tắt. |
| `STAGING_STREAMING_UI` | Đặt `true` để bật các luồng v2, Dừng, xem trước, events nháp, khôi phục và đo trong tab QA. Thiếu biến thì tắt các tính năng mới. |
| `FIREBASE_PROJECT_ID`, `FIREBASE_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_APP_ID` | Cấu hình công khai Firebase Web của staging |

Đặt repository variable `FIRSTFRAME_STAGING_ENABLED=true` sau khi VM, IAP, đĩa và DNS sẵn sàng. Chạy lại workflow `Staging` của lần push vào `dev` gần nhất nếu nó đã chạy qua. Ghi SHA từ bước deploy và kiểm `https://<hostname>/health` từ ngoài VM.

### Thử Nhập kịch bản trên staging

Workflow lấy một biến cho cả NEXT_PUBLIC_SCREENPLAY_IMPORT khi build Next và FIRSTFRAME_SCREENPLAY_IMPORT trong backend. Sau khi thay đổi, chạy lại toàn bộ workflow Staging của HEAD dev. Kiểm giá trị `screenplay_import` trong bước build và kết quả probe của trình cài đặt. Đăng nhập Google, tải lại Workspace, mở menu dự án → **Nhập kịch bản**. Chỉ dùng kịch bản được phép. Trước xác nhận, tác giả có thể hủy mà không tạo dự án.

Để dừng tạo mới, đặt STAGING_SCREENPLAY_IMPORT thành `false` rồi chạy lại workflow như trên. Giữ bảng dữ liệu và kiểm khả năng đọc bản gốc, tải PDF và tra cứu lượt nhập cũ. Không sửa env trực tiếp trên VM.

### Kiểm Streaming UI trên staging

Cờ được đóng gói khi build Next và lưu cùng từng release cho backend. Để bật hoặc tắt, đổi biến của Environment staging rồi chạy lại **toàn bộ** workflow Staging ở HEAD của dev. Đợi HTTPS, kiểm SHA đã cài và tải lại trang. Không sửa env trên VM. Tắt bằng `false` để trở về client v1 và polling. Giữ các đường đọc cũ khi còn lượt đang chạy.

Bản bật kiểm tra các cờ runtime của container. Nếu dùng Vertex, model phải khớp `gemini-3.5-flash-lite` trong Compose. Tắt cờ trước khi đổi model chưa nghiệm thu. Các adapter khác không được bật xem trước. Bản cũ thiếu biến vẫn có thể quay lui.

Mở `/workspace?streamQA=1` cùng origin API và lọc console theo `[streamQA]`. Các mốc meta v2, khối đầu, hủy, thu hồi hoặc trạng thái nháp và phục hồi chỉ xuất hiện khi đã nhận khung tương ứng. Với lượt có đo, đọc thời gian tương đối bằng ms tại khung hình đầu thấy nội dung và khi kết thúc. Giá trị null là chưa có phép đo. Không gộp mẫu tab ẩn hoặc lượt hủy với thành công. Không ghi mã lượt, nội dung, token hay dữ liệu đo lên server. Bỏ query để tắt đo.

### Khi QA đang giữ khóa bảo trì

Trước khi cài công cụ, workflow thử lấy khóa độc quyền trên thư mục `maintenance`. Chỉ khi SSH thành công và VM xác nhận `maintenance-lock=busy` thì runner mới thử lại mỗi 30 giây trong tối đa 15 phút. Runner kiểm tra HEAD của dev trước mỗi lần thử và trước khi gọi `prepare`. Nếu SHA đã cũ, lượt này ghi `deploy=skipped` và nhường cho bản mới.

Khi Summary ghi `maintenance-lock=timeout` và `deploy=blocked`, lượt này chưa đặt chỗ hay gửi gói SCP. Kiểm tra phiên QA, deploy hoặc rollback đang giữ khóa. Để phiên đó hoàn tất, sau đó chỉ chạy lại nếu SHA vẫn là HEAD của dev. Không phá khóa hoặc sửa sổ. Lỗi SSH, quyền, checksum hay phản hồi thiếu hoặc mâu thuẫn đều dừng ngay. Các bước từ `prepare` trở đi không được chạy lại tự động.

## QA Google Login và SQLite

- Dùng hai tài khoản Google thường và brief hư cấu. Gọi `/api/auth/me` trước đăng nhập để xác nhận 401. Sau popup Google, xác nhận UI lấy được phiên 200. Lưu và mở lại dự án, rồi đăng xuất và tải lại trang. Tài khoản thứ hai bị chặn khi gọi API đọc/sửa/tải PDF của tài khoản thứ nhất.
- Kiểm `findmnt --target /srv/firstframe-staging/data/backend` trên VM và đối chiếu đúng Persistent Disk. Thay backend container rồi đăng nhập lại để xác nhận dự án còn. Lưu URL, SHA và kết quả đã ẩn danh vào [PR #152](https://github.com/thomasMinh1995/firstframe-ai/pull/152).
- Tạo bản sao SQLite nhất quán bằng `sqlite3` với lệnh `.backup` hoặc API `sqlite3.Connection.backup`. Giữ bản sao ngoài VM và thử phục hồi vào thư mục dữ liệu riêng.

## Vận hành Cleanup Bot

**Cấu hình đã nghiệm thu ngày 18/12/2026** · [Bằng chứng #428](../../docs/plans/maintenance-bot-acceptance/acceptance.md) · [Quy trình đồng bộ Git riêng](../../docs/plans/staging-cleanup-bot/sync-main.md)

| Khi nào | Nơi xem kết quả | Dấu hiệu cần xử lý |
|---|---|---|
| Push lên dev | Summary của [Staging](../../.github/workflows/staging.yml) và log bước Deploy and check HTTPS | Xem riêng `deploy`, `rollback` và `cleanup`. Một lỗi dọn cuối lượt có thể chỉ là cảnh báo dù deploy đã thành công. |
| Mỗi 6 giờ, kể cả khi không deploy | Journal của `firstframe-staging-cleanup.service` trên VM | Thiếu lượt, `deferred` lặp lại, `blocked` hoặc `failed`. Không tính dry-run hoặc dọn theo deploy vào 4 mốc của timer. |
| Cần chẩn đoán | IAP vào đúng VM staging, kiểm tra chỉ đọc bên dưới | Sai SHA, mode, mount hay không xác minh được bản dự phòng thì dừng trước khi dọn. |

### Kiểm tra không xóa tài nguyên

Trên VM qua IAP, chạy từng lệnh và kiểm tra kết quả. Nếu sai máy hoặc đĩa dữ liệu chưa gắn, dừng và kiểm tra hạ tầng. Không chạy trực tiếp service để thử.

```sh
hostname -s
mountpoint /srv/firstframe-staging/data
systemctl is-enabled firstframe-staging-cleanup.timer
systemctl list-timers --all firstframe-staging-cleanup.timer
sudo -n journalctl -u firstframe-staging-cleanup.service --since '24 hours ago' --no-pager
sudo -n /usr/bin/python3 -IB /srv/firstframe-staging/maintenance/cleanup.py --timer dry-run
```

Máy phải là `firstframe-staging`. Đọc `status` kể cả khi mã thoát là 0. Với `ok`, so `current` với SHA phục vụ, `previous` với bản dự phòng, kiểm `blockers`, `candidate_names` và `removed`. Dry-run không được xóa gì. Bằng chứng triển khai thành công gồm `Deployed <SHA>` và probe HTTPS `/health` 200, `/` 200, `/api/auth/me` 401 khi chưa đăng nhập.

### Chính sách khi triển khai

Khi VM ở chế độ `apply`, workflow `Staging` kiểm tra và dọn trước SCP cũng như lúc kết thúc lượt deploy. Hai bước này dùng quyền deploy hiện có, độc lập với lịch. Nếu WIF chỉ cho phép `staging.yml`, thực hiện kiểm tra thủ công qua phiên IAP được duyệt. Không cần mở rộng WIF để dọn theo deploy.

Luôn giữ `current`, `previous` và các bản thành công gần nhất cho đủ ít nhất ba SHA khác nhau khi có đủ lịch sử. Mỗi bản cần thư mục release và cả hai tag frontend/backend. Bot đối chiếu sổ, tệp, revision và ID image, giữ cả bản đồng hạng khi chưa phân biệt được thứ tự. Deploy lặp cùng SHA chỉ tính một lần. Nếu chưa đủ ba phiên bản, Bot giữ các bản tốt hiện có.

Trước SCP, [cleanup.py](cleanup.py) đo lại sau khi dọn. Cần tối thiểu `max(4 GiB, B + Z + U + 1 GiB)` trống với B là kích thước gói staging, Z là kích thước image nén và U là kích thước luồng Docker trước nén. Cảnh báo từ 80% dung lượng đã dùng. Chặn upload khi dùng từ 90%, thiếu số byte yêu cầu, còn dưới 5% inode hoặc thiếu bằng chứng an toàn.

| Tình huống | Hành động |
|---|---|
| `deploy=blocked` | Đọc dung lượng và inode cho nơi nhận SCP, release và Docker. Không cộng dung lượng nếu dùng chung phân vùng. Xem lý do chặn, xử lý nguyên nhân và đo lại. Không xóa bản tốt thứ ba để vượt ngưỡng. |
| SCP gián đoạn, SSH lỗi hoặc sai checksum | Ghi run ID, attempt và SHA. Đối chiếu lượt đang giữ chỗ với trạng thái Actions. Để bước `finish` hoặc lượt `prepare` kế tiếp đối chiếu sổ. Gói bỏ dở có trạng thái `abandoned` phải đủ 24 giờ và qua kiểm tra an toàn mới được dọn. Không xóa tay gói đang mở hay tự sửa `ledger.json`. |
| Deploy lỗi | Xem `install_rc`, kết quả rollback và probe. Nếu chưa xác minh được bản đang phục vụ, giữ tài nguyên và kiểm tra theo mục Rollback. |
| Deploy thành công nhưng dọn lỗi | Xác minh HTTPS và bản đang phục vụ, đọc cảnh báo, kiểm tra dry-run và sổ. Không chạy lại deploy chỉ để dọn. Không dùng `docker system prune`. |

### Khi một SHA được build nhiều lần

Một SHA có thể có nhiều cặp ID. Luôn đối chiếu riêng hai vai trò. Nếu cặp không đổi, dùng chính sách giữ bản thông thường. Nếu khác, Bot đòi hỏi lịch sử theo thứ tự, dấu tệp, nhãn revision và chủ cuối của từng tag. Giữ nhóm khi SHA còn được bảo vệ, khi không chứng minh đủ ba SHA tốt khác mới hơn hoặc khi có bất kỳ tham chiếu nào chưa rõ.

1. **Trước thay đổi**, dùng chế độ `dry-run` theo hướng dẫn tạm dừng bên dưới. Kiểm mount dữ liệu riêng, khóa bảo trì, sổ rảnh, hai pin và bản tốt thứ ba. Xác nhận phiên bản bằng log deploy, `current`, `timer.sha`, `timer.tool` và SHA-256 của công cụ. Nếu deploy đổi công cụ rồi dừng trước khi phục vụ thì phải đối chiếu lại. Không sửa sổ hoặc giả lập UID.
2. **Xem trước trên VM** bằng lệnh `--timer dry-run` bên dưới. Lưu báo cáo riêng. Đối chiếu `candidate_names` với thư mục, tag và ID đầy đủ. Trong `items` và `rebuilds[sha].records`, kiểm mọi chủ của ID. Đối chiếu container đang chạy và đã dừng, nhãn, tag và digest bằng `docker image inspect`. Đo byte khả dụng cùng phân vùng trước và sau. `docker system df -v` giúp phân biệt lớp riêng và dùng chung. Không cộng các lớp dùng chung hoặc lấy kích cỡ logic làm số byte thực thu.
3. **Chỉ áp dụng khi có phê duyệt và danh sách khớp.** `prepare`, `finish` và lượt đầy đủ của timer dùng cùng bước đối chiếu dưới khóa. Rút thư mục trước, tiếp đến tag của chủ cuối. Bot lưu nhóm đã rút trong `rebuilds`. Chỉ ID cũ thuộc nhóm này, không còn tag, digest, chủ khác hoặc container mới được xét. Mỗi lệnh chỉ gỡ một ID đầy đủ với `--no-prune`. Không chạy thao tác Docker khác, QA hay khôi phục song song.
4. **Khi bị ngắt**, giữ nguyên `intent`, `done`, `id_intent` và `removed_ids`. Lượt tiếp theo kiểm lại hiệu ứng, toàn bộ bản dự phòng và tham chiếu. Lỗi Docker, ID biến mất thiếu ý định, alias mới hoặc không rõ chủ đều cần điều tra. Chỉ kết thúc hồ sơ sau khi xác minh ảnh đã mất. Không dùng lệnh dọn ảnh hàng loạt. Khi đổi về bản cũ, dừng apply trước và bảo toàn sổ. Revert mã không khôi phục ảnh. Chỉ dùng một trong các cặp đã xác minh còn tốt theo hướng dẫn rollback.
5. **Sau dọn**, so log `prepare` và `finish` trong Actions với journal của timer. Kiểm SHA, cặp ID của từng bản được giữ, dữ liệu, inode, cổng dung lượng và HTTPS 200/200/401. Lặp lại preview, xác nhận không còn ứng viên cũ và lượt sau không gỡ thêm khi đầu vào không đổi. Tách riêng thao tác thủ công, deploy và bốn mốc timer thật trong 24 giờ.

Kiểm hồi quy cục bộ bằng `python3 -B -m unittest discover -s deploy/staging/tests` và smoke Compose với dữ liệu giả. Runner GitHub dùng một lần còn thử hai build thực có lớp dùng chung, container dừng và ảnh đối chứng. Xem dòng `Hosted rebuild` trong job Compose. Không bật cờ giả runner ở máy đang sử dụng hoặc trên VM.

### Workflow dọn độc lập

Staging đã chọn systemd làm lịch duy nhất. Giữ `FIRSTFRAME_CLEANUP_SCHEDULE_ENABLED` tắt. Không đổi WIF để xử lý sự cố lịch trên VM.

`Staging cleanup` dùng Environment `staging` và IAP trên nhánh mặc định `dev`. Job yêu cầu `FIRSTFRAME_STAGING_ENABLED=true`. Nó dùng công cụ trong `/srv/firstframe-staging/maintenance` và so SHA-256 với bản trong checkout trước khi chạy. Nếu khác, kiểm tra lần deploy gần nhất. Không cài mã từ PR lên máy.

1. Khi workflow độc lập đã được cấp quyền, mở **Actions → Staging cleanup → Run workflow**, chọn `dev` và `dry-run`. Đối chiếu SHA workflow với `current`, `previous` và mã phiên bản trong container. Xem dung lượng, inode, trạng thái và lý do giữ từng mục. `candidate` là gói, release hoặc tag qua kiểm tra tại thời điểm đo. Tag chỉ được gỡ nếu đã thu hồi hết release cùng SHA và kiểm lại ID, nhãn cùng mọi tham chiếu của container. `review` cần xác minh thêm.
2. Khi đã thử phục hồi trên máy cách ly và được duyệt, đặt chế độ VM thành `apply`. Chạy tay với `apply` có giám sát. Kiểm HTTPS 200/200/401, các bản tốt được giữ cùng hai tag của mỗi bản, sổ và dung lượng thực. Lặp lại để xác nhận không xóa thêm khi không có thay đổi. Thiếu tệp chế độ tương đương `dry-run`. Yêu cầu `apply` vượt quyền VM sẽ bị từ chối.
3. Ghi run ID, SHA, dung lượng và inode, tài nguyên giữ lại, mục đã dọn và kết quả probe. Khi cần chuyển cơ chế lập lịch, phải có quyết định riêng và xác nhận lịch cũ đã dừng trước khi bật lịch thay thế.

### Tạm dừng dọn

Để dừng cả hai cơ chế, đặt `off` trên VM, tắt timer theo mục bên dưới và kiểm tra lịch GitHub vẫn tắt. Chờ lượt đang chạy kết thúc an toàn. Deploy vẫn kiểm tra dung lượng và tiêu thụ gói đã cài thành công. Lệnh sau đặt chế độ `off` trên VM qua IAP. Chỉ đổi sang `dry-run` hoặc `apply` theo chế độ đã duyệt.

```sh
sudo -n sh -ec '
  case "$1" in off|dry-run|apply) ;; *) exit 1 ;; esac
  cd /srv/firstframe-staging/maintenance
  umask 077
  tmp=$(mktemp .mode.XXXXXX)
  printf "%s\n" "$1" > "$tmp"
  mv -T "$tmp" mode
' _ off
```

Nếu công cụ lỗi, giữ `off`, kiểm tra `cleanup.py.previous` và đối chiếu với phiên bản đã duyệt. Khôi phục qua revert ở `dev` và deploy lại. Đừng sửa sổ hoặc đổi phiên bản trong lúc còn deploy. Không đưa nội dung cấu hình hay khóa vào log.

### Lịch systemd trên VM staging

[Timer](systemd/firstframe-staging-cleanup.timer) chạy tại VM vào 03, 09, 15 và 21 giờ Việt Nam. Nếu máy tắt qua mốc, systemd chạy bù một lần. Mốc 03 giờ kiểm đầy đủ. Các mốc khác kiểm nhanh và chuyển sang kiểm đầy đủ nếu lỡ lịch, có việc tồn, dư bản tốt, dùng từ 80% đĩa, dưới 4 GiB hoặc dưới 5% inode trống.

Service chạy bằng root để truy cập sổ riêng, Docker và kiểm tra tệp đang mở. Khi kết thúc một deploy thành công, Bot lưu SHA, dấu kiểm SHA-256 của công cụ, UID và thư mục SCP vào sổ. Timer đối chiếu chúng với bản đang phục vụ, OS Login và chủ thư mục dưới khóa chung. Khi bằng chứng thiếu hoặc không khớp, kiểm tra lại deploy và OS Login. Không giả lập SUDO_UID hay sửa sổ.

**Cài đặt lần đầu hoặc khi dựng lại VM sau một deploy thành công.** Từ thư mục gốc checkout dev tin cậy, dùng tài khoản vận hành có gh, gcloud và IAP. Chạy `bash deploy/staging/systemd/stage-units.sh`. Script kiểm commit, kết quả deploy và lịch GitHub. Qua IAP, nó kiểm digest, chạy dry-run, xác minh hai unit và cài vào /etc/systemd/system. Script không bật lịch và từ chối ghi đè unit khác nội dung.

**Kiểm và bật trên VM sau khi được duyệt.** Đọc báo cáo, xác nhận SHA và danh sách `candidate_names` của dry-run. Chỉ bật khi sổ rảnh, dry-run thành công, mode đúng và lịch GitHub tắt. Khi mode là apply, timer có thể dọn ngay nếu có lượt chạy bù.

```sh
sudo -n /usr/bin/python3 -IB /srv/firstframe-staging/maintenance/cleanup.py --timer dry-run
sudo -n systemctl enable --now firstframe-staging-cleanup.timer
systemctl list-timers --all firstframe-staging-cleanup.timer
sudo -n journalctl -u firstframe-staging-cleanup.service --since '24 hours ago' --no-pager
```

`ok` ghi độ sâu, dung lượng, inode và mục đã dọn. `duplicate` bỏ qua mốc đã hoàn tất, `deferred` nhường khóa cho QA hoặc deploy và kiểm lại ở mốc kế tiếp. `off` dừng công việc. Thiếu mode mặc định dry-run. `blocked` hoặc `failed` làm service báo lỗi. Kiểm journal và đĩa trước khi can thiệp. Chỉ chạy thử bằng lệnh dry-run, vì khởi động service trực tiếp có thể thực hiện dọn thật.

Tắt riêng lịch bằng `sudo -n systemctl disable --now firstframe-staging-cleanup.timer`. Kiểm tra `systemctl is-active firstframe-staging-cleanup.service` và để lượt đang chạy kết thúc. Dọn theo deploy vẫn hoạt động. Nếu phải ngừng cả hai, đặt mode off theo hướng dẫn trên và tắt timer. Tắt timer trước khi rollback về công cụ chưa hỗ trợ `--timer`.

### Khi không nhận được báo cáo

- Nếu Google Auth từ chối điều kiện WIF, kiểm tra đúng workflow và sự kiện được duyệt. Điều kiện chỉ cho phép `staging.yml` sẽ chặn `staging-cleanup.yml`. Giữ nguyên giới hạn repo, chủ sở hữu, Environment và nhánh. Biến bật lịch không cấp quyền cloud. Xác nhận riêng trước khi thay đổi WIF.
- Khi runner tạo khóa SSH lần đầu, stdout có thể chứa thông báo trước phản hồi. Công cụ in một đối tượng JSON trên dòng cuối. Job kiểm SHA, yêu cầu, trạng thái và mã thoát trước khi hiển thị báo cáo. Nếu gặp `Invalid cleanup report`, đối chiếu chế độ, phiên bản, sổ và trạng thái VM. Lệnh có thể đã chạy. Không lặp `apply` chỉ vì mất báo cáo, không chép phản hồi thô vào log.
- Khi báo `ok`, danh sách `blockers` phải là mảng trống. Lượt `full` cần có ít nhất một tài nguyên với trạng thái, tên và lý do hợp lệ. Lượt `quick` theo lịch hoặc `deferred` do deploy đang chạy không được báo đã dọn tài nguyên. Báo cáo mâu thuẫn sẽ dừng job trước khi ghi kết quả vào Summary.

## Rollback

Bản phát hành thành công trước đó nằm ở `/srv/firstframe-staging/previous`. Khi cần quay lại image của lần trước với schema tương thích, chạy:

```sh
mountpoint -q /srv/firstframe-staging/data
sudo flock -n /srv/firstframe-staging/maintenance sh -ec '
python3 -I -c "import json, sys; sys.exit(json.load(open(\"/srv/firstframe-staging/maintenance/ledger.json\"))[\"active\"] is not False)"
cd /srv/firstframe-staging/previous
unset STAGING_AI_PROVIDER STAGING_GEMINI_BACKEND STAGING_GEMINI_API_KEY STAGING_VERTEX_PROJECT_ID STAGING_VERTEX_LOCATION
unset FIRSTFRAME_STAGE_MODELS GEMINI_MODEL GEMINI_TIMEOUT_SECONDS GEMINI_MAX_CALLS GEMINI_RUN_OUTPUT_TOKENS
docker compose -p firstframe-staging --env-file staging.env -f compose.staging.yaml up --wait --no-build --pull never
ln -sfn "$(pwd -P)" /srv/firstframe-staging/current
'
```

Với thay đổi schema, phục hồi SQLite từ bản sao tương ứng. Sau rollback, đối chiếu `/health`, Google Login và việc mở lại dữ liệu. Khi `current` và `previous` trùng nhau, giữ dọn ở `off`. Xác minh một bản tốt khác trong sổ và đặt lại `previous` dưới cùng khóa trước lần deploy kế tiếp.

## Trace Story Plan từ Compose (#339)

1. Trong GitHub Environment `staging` chỉ cho nhánh `dev`, đặt biến `FIRSTFRAME_LANGFUSE_ENABLED=true` và `LANGFUSE_BASE_URL=https://jp.cloud.langfuse.com`. Đổi đích bằng origin HTTPS có tên miền và cổng nếu cần. Không dùng đường dẫn, tài khoản, query hoặc chuyển hướng. Local chỉ cho phép loopback.
2. Cấp `LANGFUSE_PUBLIC_KEY` và `LANGFUSE_SECRET_KEY` của project staging dưới dạng Environment secrets. Workflow chỉ dùng sau khi build. Cặp khóa đi qua stdin SSH, vào `staging.env` riêng của bản phát hành với quyền 0600 của root. Backend là dịch vụ duy nhất nhận khóa. Với máy chủ khác, cấp bốn biến trên lúc chạy Compose. Không in `env`, `docker inspect` toàn bộ hoặc `compose config` có giá trị.
3. Chạy `bash deploy/staging/smoke.sh` trong checkout sạch với Docker. Bài kiểm dùng thông tin giả và không gửi trace. Khi đã cho phép gửi một trace QA, chạy lệnh dưới đây với khóa có quyền đọc project và observations. Với Compose trên máy QA, thay phần `sudo docker exec` bằng `docker compose --env-file <tệp-riêng> -f compose.staging.yaml run --rm --no-deps backend` và bỏ tên container.

```sh
sudo docker exec firstframe-staging-backend-1 python -m scripts.langfuse_smoke --project firstframe-staging
```

4. Kiểm đúng ID, môi trường, SHA, 4 bản ghi và `markers=0`. `critic_failed` là lỗi giả chủ động, `plan_saved=true` là trạng thái mô phỏng. Lệnh không gọi model, ghi SQLite hoặc gửi brief. Nếu chưa thấy trace, thêm `--trace-id <id>` vào lệnh để chỉ đọc lại. Header của API chỉ xác nhận ID dự kiến, không xác nhận giao nhận.
5. Khi mất trace, vẫn kiểm checkpoint trong API. Đánh dấu thiếu bằng chứng cho lượt đo. Đặt cờ bằng `false` và triển khai lại để tắt. Xoay hoặc thu hồi khóa khi cần, kiểm cả release rollback vì mỗi bản giữ cấu hình riêng. Không đưa thư mục release vào bản sao dữ liệu QA.

Ngày 12/12/2026, image QA `bf48703f5b90c97e76d2205097f7765e70b7c2f2` trên máy kiểm gửi một trace hư cấu tới project staging Tokyo. Đã kiểm payload OTLP trước khi gửi và đọc lại qua API. HTTP 200, 4/4 bản ghi đúng ID, staging và SHA, không có 3 dấu thử. Khóa QA tạm đã được thu hồi. Đây là phép thử image độc lập. Sau khi merge vào dev, đối chiếu SHA squash trên VM trước khi đo workflow.

## Theo dõi từ brief đến PDF (#340)

Compose staging đặt `FIRSTFRAME_WORKFLOW_TRACING` theo `FIRSTFRAME_LANGFUSE_ENABLED`. Ngoài Compose cần đặt cả hai cờ thành `true` để theo dõi toàn luồng. Chế độ này chỉ xuất metadata đã lọc, kể cả khi dùng loopback. Thiếu khóa hoặc SDK không làm mất bản đang viết.

1. Chạy với dữ liệu QA hư cấu. Đối chiếu `workflow_trace_id` của bản nháp hoặc dự án với `X-FirstFrame-Trace-Id` của luồng Story Plan và PDF. Khi đọc lại bản cũ, dùng mã lưu trong `screenplay.source_outline.source` của bản chọn. Đổi brief hoặc tạo lượt nháp khác sẽ có mã riêng. Bản cũ chưa từng lưu mã có thể thiếu liên kết.
2. Lọc đúng project, môi trường, mã và release trong Langfuse. Xem theo thời gian bắt đầu. Đối chiếu `outline_raw`, `outline_repaired` nếu có, `outline_retry`, `outline_ready`, `outline_applied` và `cut_check`. Khi kiểm cuối báo `blocked`, không được có lần gọi Writer tiếp theo cho dàn cảnh đó.
3. Theo `scene_sha256` để nối Writer và góp ý. Kiểm model, hash của prompt, schema, đầu vào và kết quả, thời gian và token khi có. `provider_replay` dùng bản lưu, không cộng token lần nữa. Kiểm `selection_sha256`, `images_sha256` của bộ ảnh đã xuất và đối chiếu `pdf_sha256` bằng `shasum -a 256 <tệp.pdf>`.
4. Nếu chỉ thấy header, cần xác minh bên nhận. Nếu PDF thiếu ảnh, so bộ ảnh chọn và bộ ảnh thực có. Dùng bản trung gian cục bộ để chấm nội dung. Không suy ra kịch bản đạt metric từ một trace đầy đủ.

## Cấu hình runtime

Chọn `FIRSTFRAME_ENV` qua môi trường của tiến trình trước khi khởi động. Chỉ local tìm dotenv và biến tiến trình có ưu tiên cao hơn. Không dùng tệp môi trường có sẵn của repo để kiểm thử. Dùng checkout sạch, dữ liệu hư cấu và SQLite riêng.

| Chế độ | Cấu hình ví dụ | Khi thiếu thông tin |
| --- | --- | --- |
| Local | `FIRSTFRAME_ENV=local AI_PROVIDER=auto` | Mặc định local. Auto dùng OpenAI khi có khóa, còn lại dùng Ollama. |
| Staging | `FIRSTFRAME_ENV=staging AI_PROVIDER=disabled` | Compose lấy `FIRSTFRAME_RELEASE` từ `FIRSTFRAME_SHA`. AI tắt, Google Login và lưu dự án vẫn hoạt động. |
| Benchmark | `FIRSTFRAME_ENV=benchmark AI_PROVIDER=ollama OLLAMA_MODEL=qwen2.5:7b GOLDEN_DATASET_VERSION=v1 METRIC_VERSION=v1` | Bắt buộc SHA và cả hai phiên bản. Ghi lại trong cấu hình lượt tạo nháp để kiểm khi tiếp tục. |

Ngoài local, đặt `FIRSTFRAME_RELEASE` bằng SHA Git đầy đủ 40 ký tự của bản được đo. Log khởi động Uvicorn ghi môi trường và SHA. Profile sai hoặc thiếu SHA hợp lệ khiến backend dừng lúc khởi động. Khi gọi AI, phải chọn rõ provider và model. Staging chặn Ollama và auto. Với OpenAI, cấp `MODEL` và `OPENAI_API_KEY` ở runtime backend. Không lưu khóa trong Git, image, biến frontend hoặc báo cáo QA.

### Chọn model từng bước

Để trống `FIRSTFRAME_STAGE_MODELS` để dùng một model như cũ. Mỗi mục có dạng `bước=provider:model`. Phân cách bằng dấu phẩy, không chèn khoảng trắng. Cấu hình ví dụ sau chỉ thay bộ kiểm điểm dừng.

```text
FIRSTFRAME_STAGE_MODELS=outline_cut_review=gemini:gemini-3.8-flash
```

| Tên bước | Phạm vi |
|---|---|
| `planner` | Phân tích, Story Plan và tự kiểm plan |
| `scene_generation` | Sinh, sửa dàn cảnh và chỉ dẫn dàn dựng |
| `outline_cut_review` | Kiểm mốc khi dàn cảnh đủ điều kiện gửi kiểm |
| `writer` | Viết và sửa cảnh |
| `critic` | Nhận xét kịch bản |

Mỗi bước để trống kế thừa model chung, kể cả khi bước sinh đã đổi. Cả hai bước dàn cảnh dùng chung hạn mức. Local và benchmark có thể chọn các provider khác nhau, ví dụ `scene_generation=ollama:qwen2.5:7b,outline_cut_review=gemini:gemini-3.5-flash-lite`. Cần cấu hình xác thực từng provider. Cấu hình theo bước tắt thử nghiệm Qwen V2 vốn yêu cầu một model chung.

Trên VM, chỉ khai báo biến GitHub này khi được phép thử. Workflow Staging chỉ nhận Gemini và giữ nguyên backend, khóa, thời hạn và hạn mức. Sau triển khai, kiểm `/api/ai/status` có xác thực, đối chiếu `stage_models` với các bước đã chọn. Khi bật workflow tracing, kiểm `requested_model`, `actual_model` và `parameters` trong metadata của từng lần gọi. `model_status=unverified` nghĩa là thiếu phiên bản phản hồi hoặc chưa xác minh được theo danh sách cho phép. Không tính lượt phát lại thành lượt gửi mới.

Để khôi phục, bỏ biến và triển khai lại cùng model mặc định. Kiểm `stage_models` không còn xuất hiện. Nháp dở chỉ tiếp tục được với cấu hình đã lưu và kết quả gửi đã rõ. Giữ nháp và mở lượt riêng khi đổi cấu hình.

Ví dụ kiểm cấu hình benchmark từ thư mục backend trong checkout cô lập, không gọi model.

```sh
env PYTHON_DOTENV_DISABLED=1 FIRSTFRAME_ENV=benchmark FIRSTFRAME_RELEASE="$(git rev-parse HEAD)" \
  GOLDEN_DATASET_VERSION=v1 METRIC_VERSION=v1 AI_PROVIDER=ollama OLLAMA_MODEL=qwen2.5:7b \
  python -c 'from app.infrastructure.provider_factory import create_provider; print(create_provider().metadata.model)'
```

## Gemini trên staging (#348, #601)

AI mặc định tắt. Để thử Gemini, cần chọn dịch vụ, model và giới hạn cho một đợt đã được duyệt. Ghi lại cấu hình cũ, SHA và tên secret để có thể quay lại. Chỉ dùng nội dung hư cấu được phép gửi.

### Chọn dịch vụ

Cấu hình GitHub Environment `staging` dành cho nhánh `dev`. Đặt các variable trong bảng bên dưới và secret tương ứng với dịch vụ.

| `GEMINI_BACKEND` | Secret | Điều kiện |
| --- | --- | --- |
| Không đặt hoặc `developer` | `GEMINI_API_KEY` | Dùng Gemini Developer API như trước. Giữ dự án miễn phí riêng, không gắn billing. Kiểm [điều khoản](https://aistudio.google.com/docs/terms#unpaid-services) và [hạn mức](https://aistudio.google.com/rate-limit). |
| `vertex` | `VERTEX_PROJECT_ID` | Đặt `VERTEX_LOCATION=global`. Đây là ID dự án đích, dùng secret để GitHub che giá trị trong log. Vertex xác thực bằng danh tính runtime, không dùng khóa Developer. |

GitHub Actions dùng `developer` khi không có giá trị cho variable. Trong môi trường backend hoặc script runtime, đặt biến thành chuỗi rỗng tường minh sẽ báo lỗi. Không chuyển sang dịch vụ khác khi lỗi xác thực, hết hạn mức hoặc quá thời gian.

### Trước khi chọn Vertex

1. Kiểm tra dự án đích, API Vertex AI, model hỗ trợ [global](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/locations), nơi xử lý dữ liệu, hạn mức và điều kiện tín dụng còn hiệu lực. Không suy ra Welcome Credit chắc chắn chi trả từ trạng thái `configured`. Nếu thiếu điều kiện, giữ cấu hình cũ. Không nâng cấp billing, đổi liên kết thanh toán, tự bật API hay cấp IAM.
2. Kiểm tra [ADC](https://docs.cloud.google.com/docs/authentication/application-default-credentials) của ứng dụng. Trên GCE cần truy cập metadata từ container, VM có scope `cloud-platform` và danh tính gắn với VM có quyền hiệu lực [`aiplatform.endpoints.predict`](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/access-control) trên dự án đích, kể cả quyền kế thừa. Kiểm bằng Policy Troubleshooter với danh tính VM. Tài khoản của workflow deploy có vai trò riêng. Không chép tệp khóa, token, ADC cá nhân hoặc thông tin xác thực GitHub vào release.
3. Backend local dùng ADC của người phát triển và biến trong [backend/.env.example](../../backend/.env.example). Đặt `AI_PROVIDER=gemini`, `GEMINI_BACKEND=vertex`, `GEMINI_MODEL`, `VERTEX_PROJECT_ID`, `VERTEX_LOCATION=global` rồi tạo lại backend. Luôn khai báo rõ dự án đích, độc lập với Firebase và dự án chứa VM. Công cụ `scripts.gemini_probe` chỉ dành cho Developer.

### Áp dụng và khôi phục

1. Đặt `STAGING_AI_PROVIDER=gemini` khi sẵn sàng và chạy lại workflow `Staging` của lần push mới nhất vào `dev`. Chỉ đổi biến trên GitHub chưa thay đổi container. Sau build, job truyền cấu hình đã chọn qua stdin của SSH. Từng release lưu `staging.env` với quyền 0600. Không in môi trường, `docker inspect` của container, kết quả `compose config` hay lưu thư mục release làm bằng chứng.
2. Kiểm HTTPS `/health` trả 200 và `/api/ai/status` trả 401 nếu chưa đăng nhập. Sau đăng nhập đối chiếu `status=configured`, `gemini_backend`, model, giới hạn và SHA. Mở lại dự án đã lưu. Các bước này không gọi model và chưa xác nhận ADC, quyền, quota hay chi phí. Lần gọi thật cần được duyệt riêng. Dừng khi gặp lỗi 401/402/403/429, timeout hoặc phản hồi sai schema.
3. Để quay lại, đặt `GEMINI_BACKEND=developer`, khôi phục model, giới hạn và tham chiếu `GEMINI_API_KEY` rồi triển khai lại. Để tắt AI, đặt `STAGING_AI_PROVIDER=disabled`, triển khai lại và xác nhận `status=disabled`. Nếu cần dừng Developer ngay, vô hiệu hóa khóa tại nguồn theo quy trình vận hành.
4. Installer kiểm SHA và backend khi chuyển release. Nếu sai, nó thử quay về bản trước. [Rollback](#rollback) cũng khôi phục cấu hình cũ, vì vậy kiểm lại trạng thái sau đó. Release Gemini cũ chưa có nhãn được nhận diện là Developer.
5. Khi đổi backend giữa lượt, tạo lượt mới hoặc khôi phục đúng cấu hình cũ để tiếp tục. Nếu prompt, model, giới hạn hoặc quy tắc ngôn ngữ đã thay đổi, khôi phục riêng backend có thể chưa đủ. Khi thấy `configuration_changed`, vẫn có thể đọc bản nháp cũ và bắt đầu lượt mới.

### Biến và ngân sách

| Variable | Giá trị thử | Giới hạn |
| --- | --- | --- |
| `STAGING_AI_PROVIDER` | `disabled` | `disabled` hoặc `gemini` |
| `GEMINI_BACKEND` | `developer` | `developer` hoặc `vertex`, chỉ áp dụng khi chọn Gemini |
| `VERTEX_LOCATION` | `global` | Chỉ cần cho Vertex, chưa hỗ trợ vùng khác |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Tên model đã kiểm |
| `GEMINI_TIMEOUT_SECONDS` | 180 | 1–180, tôn trọng thời hạn ngắn hơn của bước |
| `GEMINI_MAX_CALLS` | 1 | 1–32 lần gửi, gồm lần lỗi |
| `GEMINI_RUN_OUTPUT_TOKENS` | 1024 | Từ số lần gọi tới 131072 |

Một lần chạy nháp tự động chia sẻ lịch sử gọi giữa các bước và khi tiếp tục. Chạy từng bước tính theo một yêu cầu thao tác, gồm lần thử lại trong thao tác đó. Mỗi lần gửi lấy phần nguyên ngân sách đầu ra chia số lần gọi, tối đa 4096 token. Không chuyển phần dư sang lần sau. Đọc lại kết quả đã lưu không tốn lượt. Giới hạn này không bao gồm token đầu vào hay các yêu cầu riêng của người khác. Cấu hình một lần gửi chỉ dành cho phép thử, chưa đủ chạy trọn phim.

### Nhập PDF phim điện ảnh

`STAGING_SCREENPLAY_PDF_IMPORT` mặc định tắt. Khi được duyệt thử PDF, đặt biến này và `STAGING_SCREENPLAY_IMPORT` thành `true` rồi chạy lại toàn bộ workflow Staging của HEAD dev. Cờ PDF có hiệu lực ở cả build Next và backend. Đổi biến không thay bản đang chạy. Không chỉnh trực tiếp env trên VM.

1. Trước khi mở, kiểm [báo cáo kỹ thuật](../../docs/plans/import-screenplay-pdf/acceptance.md), quyền dùng dữ liệu và khả năng khôi phục bản sao DB. Chỉ dùng PDF tổng hợp P01 để smoke.
2. Kiểm SHA, `screenplay_pdf_import=true`, job compose và probe. Đăng nhập, mở menu dự án, chọn Nhập kịch bản và kiểm PDF VNI. Kiểm worker cùng origin, không POST trước xác nhận. Hủy một lượt, sau đó tạo v1, kiểm nguồn trang, câu cuối, sửa, tải lại và xuất.
3. Dừng thử nếu thiếu chữ, sai người nói không cảnh báo, lỗi lưu hoặc lộ dữ liệu. Đặt riêng `STAGING_SCREENPLAY_PDF_IMPORT=false` rồi build và triển khai lại. Kiểm `screenplay_pdf_import=false`, PDF bị ẩn, TXT/Fountain vẫn dùng được khi cờ chính bật. Giữ DB và phiên bản server đọc được v2. Kiểm tra cứu, đọc nguồn, lưu và xuất dự án đã tạo.
4. Khi bộ cài phát hiện cờ lệch, kiểm trạng thái rollback và SHA đang chạy. Release cũ thiếu cờ được phép khi kiểm tra cấu hình, nhưng sau khi đã có dữ liệu v2 chỉ dùng bản có thể đọc và lưu phim dài.
