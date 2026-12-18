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
| `FIREBASE_PROJECT_ID`, `FIREBASE_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_APP_ID` | Cấu hình công khai Firebase Web của staging |

Đặt repository variable `FIRSTFRAME_STAGING_ENABLED=true` sau khi VM, IAP, đĩa và DNS sẵn sàng. Chạy lại workflow `Staging` của lần push vào `dev` gần nhất nếu nó đã chạy qua. Ghi SHA từ bước deploy và kiểm `https://<hostname>/health` từ ngoài VM.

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

Ví dụ kiểm cấu hình benchmark từ thư mục backend trong checkout cô lập, không gọi model.

```sh
env PYTHON_DOTENV_DISABLED=1 FIRSTFRAME_ENV=benchmark FIRSTFRAME_RELEASE="$(git rev-parse HEAD)" \
  GOLDEN_DATASET_VERSION=v1 METRIC_VERSION=v1 AI_PROVIDER=ollama OLLAMA_MODEL=qwen2.5:7b \
  python -c 'from app.infrastructure.provider_factory import create_provider; print(create_provider().metadata.model)'
```

## #348 · Gemini trên staging

Giữ project Gemini riêng ở gói miễn phí và **không liên kết billing**. Chỉ dùng brief hư cấu được phép gửi cho dịch vụ. Xem [điều khoản](https://aistudio.google.com/docs/terms#unpaid-services) và [hạn mức](https://aistudio.google.com/docs/rate-limits) trước một đợt kiểm mới.

1. Trong GitHub Environment `staging` chỉ dành cho `dev`, đặt secret `GEMINI_API_KEY`. Đặt các variable dưới đây. Mặc định AI tắt. Khi cần thử có kiểm soát, đổi `STAGING_AI_PROVIDER` thành `gemini` cho đúng đợt được duyệt rồi triển khai lại bản `dev` hiện tại.
2. Job deploy cấp khóa sau khi build qua stdin của SSH. Tệp `staging.env` của mỗi release chỉ root đọc được, mode 0600. Tránh in `docker inspect` của container, `compose config`, biến môi trường hoặc lưu cả thư mục release làm bằng chứng.
3. Kiểm HTTPS `/health` trả 200. `/api/ai/status` cần đăng nhập, trả 401 nếu thiếu phiên. `configured` chỉ xác nhận cấu hình và SHA, không đo quota. So sánh mã trace với release, model thực và token sau yêu cầu được phép. Dừng khi gặp 402, 429, timeout hoặc phản hồi sai schema.
4. Để tắt, đặt `STAGING_AI_PROVIDER=disabled`, triển khai lại và xác nhận `disabled`. Nếu cần dừng ngay, vô hiệu hóa khóa tại nguồn. Rollback có thể khôi phục cấu hình của bản trước, cần kiểm lại trạng thái sau rollback.

| Variable | Giá trị thử | Giới hạn |
| --- | --- | --- |
| `STAGING_AI_PROVIDER` | `disabled` | `disabled` hoặc `gemini` |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Tên model đã kiểm |
| `GEMINI_TIMEOUT_SECONDS` | 180 | 1–180, tôn trọng thời hạn ngắn hơn của bước |
| `GEMINI_MAX_CALLS` | 1 | 1–32 lần gửi, gồm lần lỗi |
| `GEMINI_RUN_OUTPUT_TOKENS` | 1024 | Từ số lần gọi tới 131072 |

Một lần chạy nháp tự động chia sẻ lịch sử gọi giữa các bước và khi tiếp tục. Chạy từng bước tính theo một yêu cầu thao tác, gồm lần thử lại trong thao tác đó. Mỗi lần gửi lấy phần nguyên ngân sách đầu ra chia số lần gọi, tối đa 4096 token. Không chuyển phần dư sang lần sau. Đọc lại kết quả đã lưu không tốn lượt. Giới hạn này không bao gồm token đầu vào hay các yêu cầu riêng của người khác. Cấu hình một lần gửi chỉ dành cho phép thử, chưa đủ chạy trọn phim.
