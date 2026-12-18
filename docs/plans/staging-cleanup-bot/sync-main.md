# Đồng bộ dev sang main và giữ mốc khôi phục

**Quyền ghi mặc định tắt.** [Nghiệm thu #428](../maintenance-bot-acceptance/acceptance.md) · [Vận hành staging](../../../deploy/staging/README.md) · [Xác minh của chủ repo](../main-sync-rule-evidence/plan.md)

Dọn staging chạy độc lập với đồng bộ Git. Đồng bộ không dùng SSH vào VM và không triển khai production. Lần đầu ngày 18/12/2026 đã tạo [`sync-2026.12.18.001`](https://github.com/thomasMinh1995/firstframe-ai/tree/sync-2026.12.18.001) tại `180612a`. Luôn đọc lại ref thay vì dùng lại các giá trị đó.

## Kiểm tra chỉ đọc

Từ checkout sạch đã review, dùng tài khoản chủ repo và Python 3.12 trở lên. Các lệnh dưới đây không cấp quyền hay gửi yêu cầu đồng bộ.

```sh
python3 -B -m deploy.verify_main_rules --check-locked
git ls-remote origin refs/heads/main refs/heads/dev 'refs/tags/sync-*'
```

Bốn ruleset trong [main_rules.py](../../../deploy/main_rules.py) phải hoạt động và có danh sách ngoại lệ rỗng. Kiểm tra thêm trong Settings của repo và Environment `main-sync`. Cờ repo `FIRSTFRAME_MAIN_SYNC_ENABLED` phải tắt hoặc vắng mặt, không có `MAIN_SYNC_TOKEN` ở repo hoặc Environment. Chỉ nhánh `dev` được vào môi trường, cần chủ repo duyệt, không cho quản trị viên bỏ qua. Lệnh `--check-locked` chỉ kiểm tra ruleset và danh tính.

Chỉ sau khi xác minh khóa, chạy **Actions → Preview main sync → Run workflow** trên `dev`, để trống `confirmation`. Kiểm tra `test` và `preview` thành công, `publish` bị bỏ qua. Đọc báo cáo Summary, so các tệp nhạy cảm và ba lượt push tương ứng của Checks, mobile, staging. [Bot](../../../deploy/main_sync.py) đòi đúng dòng `Deployed <SHA>` trong bước HTTPS thành công. Job bỏ qua SHA cũ không đủ bằng chứng. Báo cáo xác minh lúc triển khai, không đo trực tiếp VM hiện tại.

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

1. Chỉ trình duyệt khi kết quả là `fast-forward`. Ghi đủ `M D sync-YYYY.MM.DD.NNN` theo thứ tự main cũ, dev đã deploy, tên tag chưa dùng. Số thứ tự mỗi ngày Việt Nam bắt đầu từ 001. Nếu SHA, ngày, tag hoặc bằng chứng đổi, dừng và lấy preview cùng xác nhận mới.
2. Xác minh mốc phục hồi cho **M** như phần dưới. Kiểm tra không có lượt ghi khác. Chỉ sau xác nhận riêng mới dùng token cài đặt ngắn hạn của App FirstFrame Main Sync 504, giới hạn đúng repo. Cần đọc Actions và Metadata, ghi Contents và Workflows, không cấp Administration. Đặt secret tạm `MAIN_SYNC_TOKEN` trong `main-sync`, giữ khóa riêng của App ngoài Actions. Không đưa thông tin xác thực vào chat, đối số hay log.
3. Chỉ đặt `FIRSTFRAME_MAIN_SYNC_ENABLED=true` cho lượt này. Khởi chạy [workflow](../../../.github/workflows/sync-main.yml) trên dev với đúng bộ ba đã duyệt. Chờ test và preview đạt. Đối chiếu tên job `publish / Approve …`, run ID, lần chạy đầu và môi trường đang chờ. Nếu thiếu hoặc sai giá trị, dừng và thu hồi quyền.
4. Chỉ thêm ngoại lệ cho App 6268126 tại quy tắc cập nhật main (29775029) và tạo tag mới (29775030). Luôn giữ cấm xóa, force push main, sửa và xóa tag. Chủ repo chạy [trình xác minh](../main-sync-rule-evidence/plan.md) trên máy tin cậy, dùng đúng nhận xét vừa tạo để duyệt Environment. Bằng chứng gắn với lượt, bộ ba và phiên bản quy tắc, hiệu lực tối đa 15 phút. Không dùng mã từ log.
5. [Job ghi](../../../.github/workflows/publish-main.yml) kiểm lại các điều kiện. [Chương trình đồng bộ](../../../deploy/publish_main.py) thử quyền Git rồi gửi duy nhất hai ref trong một giao dịch atomic. Không force, không tách lượt và không tự tăng số tag khi gặp lỗi.
6. **Kết thúc cả khi lỗi hoặc hủy.** Thu hồi token, xác minh truy cập bị từ chối, gỡ secret tạm, tắt cờ và gỡ đúng hai ngoại lệ của App. Kiểm tra lại toàn bộ mục chỉ đọc ở trên. Nếu còn quyền, ngừng lượt tiếp theo và báo chủ repo. Tránh thay đổi quy tắc trong khi giao dịch còn đang chạy.

### Đọc lại kết quả

Thay tên tag bằng tên của giao dịch cần kiểm tra. Giữ cả dòng đối tượng tag và dòng `^{}` chỉ commit sau khi bóc chú thích.

```sh
tag=sync-2026.12.18.001
git ls-remote origin refs/heads/main "refs/tags/$tag" "refs/tags/$tag^{}"
```

| Trạng thái remote | Cách xử lý |
|---|---|
| Main và commit của tag cùng là D | Kiểm tra chú thích, đối chiếu ID đối tượng tag với `oid` trong `receipt.json`. Kiểm M, D, tên tag, lượt, người duyệt, mốc phục hồi và CI. Lưu biên nhận độc lập với Actions. Kiểm Checks trên main đúng D. |
| Main vẫn là M, tag chưa có | Chưa có bằng chứng ghi thành công. Đọc lỗi và lập lại preview trước khi xin duyệt một lượt mới. |
| Chỉ có một ref đúng, thiếu biên nhận, CI thất bại hoặc không đọc được remote | Giữ khóa. Đối chiếu lịch sử duyệt, hai ref và artifact. Không đẩy lại, sửa tag hoặc reset main để xử lý kết quả chưa rõ. |

## Khi cần lấy lại phiên bản cũ

- **Mốc trước lần đầu.** Dùng bundle riêng của `87a6c77` và [SHA-256 đã xác minh](../maintenance-bot-acceptance/acceptance.md). Kiểm checksum trước khi mở. URL ký có hạn, không công bố URL. Khi cần dùng lại, xác minh quyền đọc đúng object và phiên bản.
- **Các lượt tiếp theo.** Bot tìm tag có chú thích trỏ đến M và xác minh biên nhận trong tag. Nếu không có tag phù hợp, phải có bản sao độc lập khớp M. Trong `main-sync`, cung cấp URL HTTPS chỉ đọc qua secret `MAIN_SYNC_BACKUP_URL` và SHA-256 qua biến `MAIN_SYNC_BACKUP_SHA256`. Không mặc định dùng bundle của lần đầu cho main mới. Không bỏ qua lỗi xác minh tag.
- Khôi phục vào kho Git trống tách biệt, không mượn object. Với bundle, kiểm `git bundle verify` rồi lấy `refs/heads/main` của bundle. Với tag, đọc chú thích và lấy commit `^{commit}`. Tạo nhánh phục hồi trong kho thử, chạy `git fsck --full --strict`, so SHA và cây tệp trước khi dùng.
- Muốn đưa mã cũ trở lại bản ổn định thì tạo commit phục hồi có review trên dev, chạy lại CI và staging, đồng bộ thành phiên bản mới. Không dời tag cũ và không reset main.
- **Khôi phục dịch vụ** cần thêm image hoặc khả năng dựng lại, cấu hình phù hợp, kiểm tra schema và bản sao dữ liệu riêng. Tag không giữ SQLite, tài liệu người dùng ngoài Git, bí mật, image Docker hoặc thay đổi chưa commit. Bot dọn vẫn phải giữ `current` và `previous`. Không giữ mọi image theo tag Git.

### Thử lại hai mốc đã nghiệm thu

Từ checkout tin cậy đã có tag, đặt `BUNDLE` thành đường dẫn tuyệt đối của bundle trước đồng bộ đã tải về bằng quyền chỉ đọc. Ví dụ này chỉ dùng hai mốc ngày 18/12/2026. Đối chiếu tag với biên nhận trước khi chạy. Lệnh tạo hai kho bare riêng dưới thư mục tạm và in vị trí để kiểm tra. Không chuyển nhánh trong checkout đang mở.

```sh
(
  set -eu
  umask 077
  export GIT_ALLOW_PROTOCOL=file
  test -f "$BUNDLE"
  test "$(shasum -a 256 "$BUNDLE" | cut -d' ' -f1)" = 'e6b675ddc9f2257d69029d27365952be3350116a84bf9857f9af22b4b72d8c2c'
  src=$(git rev-parse --path-format=absolute --git-common-dir)
  tag=refs/tags/sync-2026.12.18.001
  test "$(git rev-parse "$tag")" = 'ea11d62488c0d289e7a19289d521bd92bba1c495'
  target=$(mktemp -d)
  echo "$target"
  git init -q --bare "$target/before.git"
  git -C "$target/before.git" bundle verify "$BUNDLE"
  git -C "$target/before.git" fetch --no-tags "$BUNDLE" refs/heads/main
  git init -q --bare "$target/after.git"
  git -C "$target/after.git" fetch --no-tags "$src" "$tag:$tag"
  for point in before after; do
    dir="$target/$point.git"
    git -C "$dir" branch restore 'FETCH_HEAD^{commit}'
    git -C "$dir" symbolic-ref HEAD refs/heads/restore
    git -C "$dir" fsck --full --strict
    git -C "$dir" rev-parse HEAD 'HEAD^{tree}'
  done
)
```

So từng cặp SHA và cây Git với bảng phục hồi trong hồ sơ nghiệm thu. Dừng nếu thiếu object, sai mã băm hoặc khác cây. Không đẩy nhánh thử lên remote.

## Lịch sử triển khai

Nhánh feature từ `dev@5e7d81de774216e933e9002bb080e81ff62b9367`. Thêm test trước khi sửa, chạy `python3 -m unittest discover -s tests/main_sync -p 'test_preview.py'`. Đỏ khi chưa có quyết định cho cả hai chiều lịch sử. Xanh khi bao phủ các hàng của bảng, mốc đổi ngày, tag trùng và trường hợp không có bằng chứng staging. Dùng repo tạm cùng phản hồi GitHub giả. Kiểm suite, actionlint, frontend, diff và CI của PR trước khi xin phép squash.

Sáu kiểm tra trên hai repo Git giả cục bộ đã đạt. Từ chối tag giữ nguyên main, fast-forward giữ đúng SHA, lấy lại được bản cũ chưa có tag, trùng tag không ghi đè, khôi phục được tag đầu trên nhánh riêng sau lần đồng bộ thứ hai, và lịch sử phân kỳ không để lại tag thừa. Kết quả vận hành thật được ghi tại [#504](https://github.com/thomasMinh1995/firstframe-ai/issues/504).

| Task | Nhánh vào `dev` | Phụ thuộc | Mẫu PR | Dự toán |
|---|---|---|---|---:|
| [#433 · Phân tích hai nhánh](https://github.com/thomasMinh1995/firstframe-ai/issues/433) | `feat/main-sync-preview` | Độc lập với các task dọn | [Task 5](pr-sync-a-body.md) | 390 |
| [#434 · Đồng bộ và tạo tag](https://github.com/thomasMinh1995/firstframe-ai/issues/434) | `feat/main-sync-version` | Sau khi #433 đã squash | [Task 6](pr-sync-b-body.md) | 470 |

Feature `feat/main-sync-version` → `dev`, sau #436 tại `5ed4ff65153871d912e810ce59626c490292bb39`. Dự toán 470 dòng. Dùng `python3 -m unittest discover -s tests/main_sync -p 'test_publish.py'`. Đỏ khi thiếu giao dịch main và tag. Xanh khi giao dịch thành công trên Git tạm, phục hồi được main cũ và tag cũ, các lỗi quyền, ref, phiên bản, kết nối và chạy lặp không sinh trạng thái dở dang.
