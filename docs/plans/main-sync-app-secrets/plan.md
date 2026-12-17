# Khôi phục bước ghi của main-sync

[Issue #513](https://github.com/thomasMinh1995/firstframe-ai/issues/513) · Fix cho [#504](https://github.com/thomasMinh1995/firstframe-ai/issues/504). Một [PR nháp](pr-1-body.md) từ `fix/main-sync-app-secrets` vào `dev`, nền `2137c011a3d34b5fa6ebe3b03428677fab70dbff`. Dự kiến 170–300 dòng thêm và xóa, tối đa 499.

## Bằng chứng và phạm vi

- [Job 154461159575](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/50097743123/job/154461159575) nhận token và URL khôi phục rỗng. Job dừng trước bước đọc ref. Cờ và token tạm đã gỡ, token bị thu hồi và bốn quy tắc đã khóa. Main vẫn ở `af52891`, chưa có tag.
- Phép thử chỉ đọc trên GitHub cho thấy cả hai loại token App đều nhận `pull=false` và `push=false` qua API repo. Dịch vụ Git nhận push trả 403 cho token chỉ đọc và 200 cho token ghi. Đây là chốt kế tiếp có thể chặn App sau khi truyền được secret.
- Chỉ chuẩn bị PR nháp. Không đổi cấu hình GitHub, chạy job ghi, dùng khóa thật để thử, cấp admin, merge hoặc cập nhật main và tag. Cần duyệt lại bộ SHA và tag sau khi dev thay đổi.

## Thứ tự và nghiệm thu

1. Thêm ca lỗi trên nền rồi chạy `GIT_ALLOW_PROTOCOL=file python3 -B -m unittest discover -s tests/main_sync` ở checkout sạch. Kỳ vọng đỏ vì thiếu khai báo và ánh xạ secret, nhầm quyền repo với quyền token App, thiếu kiểm tra Git trước khi ghi.
2. Truyền riêng hai secret theo [hướng dẫn GitHub](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows). Giữ môi trường main-sync ở job ghi. Báo tên biến thiếu, không in giá trị. Lần sau có biên nhận hợp lệ thì không cần URL khởi tạo.
3. Chỉ nhận [token cài đặt](https://docs.github.com/en/rest/apps/installations#list-repositories-accessible-to-the-app-installation) giới hạn đúng repo. Kiểm tra [Git dry-run](https://git-scm.com/docs/git-push#Documentation/git-push.txt---dry-run) với cùng hai ref và hook trước giao dịch atomic. Giữ xác minh chủ repo, phiên bản bốn quy tắc, App duy nhất, CI, staging, backup, biên nhận và kiểm tra lại ref.
4. Xanh khi token chỉ đọc, sai phạm vi, sai bằng chứng hoặc ref đổi không thể ghi. Chạy các ca Git trên repo tạm, actionlint, kiểm tra frontend theo lockfile, kiểm diff và tự review. Theo dõi CI trên đúng SHA của PR. Không dùng PR để thử các secret thật.

## Kết quả trước PR

- RED trên SHA nền với 6 ca mới. 10 lần kiểm tra thất bại và 2 lỗi, tính cả các tình huống con. Đã xác nhận Git cũ chọn helper được cấu hình sẵn trong bài thử riêng bằng dữ liệu giả.
- GREEN với 42/42 ca trên từng bản Python 3.12, 3.13 và 3.15. Git HTTP cục bộ trả 403 không có POST. Khi được phép có hai lượt đọc thông tin nhận push và đúng một POST cập nhật hai ref. Thay đổi dev sau lần thử bị hook chặn.
- Actionlint 1.7.12 đạt cho hai workflow. Đã phân tích YAML và kiểm tra nhập mô-đun trong checkout chỉ có ba tệp của job ghi. Khi thiếu token hoặc checksum, lệnh dừng và báo tên biến.
- Frontend cài theo lockfile từ bộ nhớ đệm. Typecheck, lint, 40 bộ kiểm thử, build và kiểm diff đạt. Không đưa tệp tự sinh của Next.js vào PR.
- Khi vận hành vẫn cần chủ repo kiểm tra quyền đã cấp cho App và danh sách ngoại lệ theo [quy trình xác minh](../main-sync-rule-evidence/plan.md). Lần thử Git không xác nhận quyền vượt quy tắc. GitHub áp dụng quy tắc khi nhận giao dịch thật.
