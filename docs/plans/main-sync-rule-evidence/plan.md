# Xác minh ngoại lệ trước khi duyệt đồng bộ

Fix [#507](https://github.com/thomasMinh1995/firstframe-ai/issues/507) của [#504](https://github.com/thomasMinh1995/firstframe-ai/issues/504), sau #497. Một [PR](pr-1-body.md) từ `fix/main-sync-rule-evidence` vào `dev` tại `67c48cb73d3d6f1a5d2586d24c2226f0c6b47823`. Dự kiến 320–450 dòng thêm và xóa, tối đa 499.

## Mục tiêu và thứ tự

1. Viết ca hồi quy cho bằng chứng của chủ repo khi GitHub ẩn trường ngoại lệ. Chạy `GIT_ALLOW_PROTOCOL=file python3 -B -m unittest discover -s tests/main_sync` trên nền. Kỳ vọng đỏ vì Bot chưa hỗ trợ bằng chứng ngoài.
2. Tách lệnh chỉ đọc trên máy chủ repo khỏi job ghi. Kiểm tra đúng bốn quy tắc của #497, phạm vi, ngoại lệ và phiên bản. Chủ repo xác nhận kết quả bằng nhận xét duyệt môi trường main-sync trên GitHub. Không truyền token cá nhân vào Actions.
3. Bot đối chiếu đúng người duyệt, môi trường, repo, run, lần chạy đầu, main, dev, tag, hạn và phiên bản quy tắc trước giao dịch. Không suy ra danh sách rỗng từ dữ liệu bị ẩn. Giữ kiểm tra backup, preview, CI, staging, atomic push và biên nhận.
4. Xanh khi chỉ dữ liệu hợp lệ được chấp nhận. Kiểm thay đổi chính sách, sai danh tính, thiếu trường, dùng lại bằng chứng, hết hạn và không gửi Git khi lỗi. Dùng Git giả lập, kiểm workflow, chạy typecheck, lint, test, build từ frontend và kiểm diff trước PR. Tự review và theo dõi CI.

Không bật ghi, cấp quyền, thêm ngoại lệ, dùng khóa App, chạy publish, cập nhật main hay tạo tag thật. Giữ #504 mở cho bước vận hành riêng.

## Cách dùng cho FirstFrame

[GitHub chỉ trả danh sách ngoại lệ cho người có quyền sửa quy tắc](https://docs.github.com/en/rest/repos/rules#get-a-repository-ruleset). Chủ repo dùng GitHub CLI trên máy của mình, từ bản mã sạch đã review và tin cậy, Python 3.12 trở lên. Không chạy mã PR chưa duyệt với tài khoản chủ repo. Không chép token cá nhân vào Actions.

**Khi đang khóa**, chạy `python3 -B -m deploy.verify_main_rules --check-locked` ở gốc repo. Lệnh chỉ GET, yêu cầu cả bốn danh sách hiện rõ và rỗng. Không phát mã. Không đổi cờ ghi hay tự cấp ngoại lệ khi kiểm tra thất bại.

**Chỉ khi chủ repo đã cho phép một lần đồng bộ riêng** và đã chuẩn bị đủ điều kiện của [quy trình đồng bộ](../staging-cleanup-bot/sync-main.md), chờ đúng job main-sync của lần chạy đầu trên dev. Hai quy tắc 29775027 và 29775028 phải không có ngoại lệ. Hai quy tắc 29775029 và 29775030 mỗi quy tắc chỉ cho phép GitHub App 6268126 ở chế độ always. Thiếu trường hoặc sai cấu hình thì dừng.

1. Đối chiếu run ID, hai SHA đầy đủ và tag với preview và tên job đang chờ. Thay bốn tham số trong lệnh `python3 -B -m deploy.verify_main_rules RUN_ID MAIN_SHA DEV_SHA TAG`. Lệnh kiểm tra rồi in bộ giá trị và một dòng bắt đầu bằng `ff-rules-v1`. Lệnh không gửi phê duyệt.
2. Tại [Review deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments) của chính lượt đó, chọn main-sync. Chỉ dán dòng mã từ kết quả vừa tự chạy vào ô nhận xét sau khi đối chiếu. Không lấy mã từ log, PR hay người khác. Duyệt trên GitHub sẽ cho job chạy thật.
3. Bot đọc [lịch sử duyệt trên GitHub](https://docs.github.com/en/rest/actions/workflow-runs#get-the-review-history-for-a-workflow-run). Danh tính chủ repo và nội dung nhận xét do GitHub xác thực. Mã SHA-256 chỉ liên kết dữ liệu, không tự chứng minh danh tính. Không có đường nhập mã từ workflow input.
4. Bot so lại quy tắc và mốc cập nhật UTC. Mã có hiệu lực tối đa 15 phút tính từ khi tạo đến lúc Bot kiểm tra. Từ chối khi quá hạn, sai lượt, chạy lại, đổi bộ giá trị hoặc đổi quy tắc. Nếu thất bại hãy kiểm tra ref, làm mới preview và bắt đầu lượt mới. Không sửa hoặc bỏ qua chốt.

Giới hạn còn lại là GitHub không khóa thay đổi ruleset cùng giao dịch Git. Giữ nguyên cấu hình từ lúc kiểm tra đến lúc nhận biên nhận. Việc đổi chủ, môi trường, App hay ID ruleset cần review lại chính sách trong `deploy/main_rules.py`.

## Kết quả trước PR

- RED trên `67c48cb`. Đã tái hiện `KeyError: bypass_actors` ở bước duyệt với phản hồi thiếu trường. 25 ca cũ qua, 4 ca mới chưa có mô-đun xác minh.
- GREEN trên Python 3.12, 3.13, 3.15 với Git chỉ dùng giao thức file. 33/33 ca mỗi bản, gồm kiểm mã của chủ repo đến biên nhận trên remote cục bộ. Sau khi bổ sung test workflow đã sửa thứ tự đọc tệp trong test và chạy lại. Actionlint đạt cả hai workflow.
- Kiểm tra thật chỉ dùng GET. Bốn quy tắc đang khóa. Bốn phiên bản công khai khớp bản chủ repo sau khi chuẩn hóa về UTC. Lượt [preview cũ](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50068559577) bị từ chối vì đã kết thúc. Không phát mã duyệt.
- Frontend cài bằng `npm ci --offline --no-audit --no-fund`. Typecheck, lint, 40 bộ test, build và kiểm diff đều đạt. Không đưa thay đổi Next.js sinh tự động vào PR.
