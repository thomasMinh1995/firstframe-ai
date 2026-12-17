Closes #507

Liên quan #504. Giữ phần vận hành mở. PR này không bật đồng bộ hoặc thay đổi quyền GitHub.

## Thay đổi

- Chủ repo kiểm tra tường minh danh sách ngoại lệ của 4 ruleset trên máy riêng trước khi duyệt. Dùng nhận xét Review deployments đã được GitHub xác thực làm bằng chứng cho đúng lượt chạy.
- Bot đối chiếu danh tính, môi trường, hai SHA, tag, phiên bản quy tắc và hạn 15 phút. Không yêu cầu admin. Từ chối khi thiếu bằng chứng hoặc quy tắc thay đổi.
- [Plan và cách dùng](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/main-sync-rule-evidence/docs/plans/main-sync-rule-evidence/plan.md). GitHub không khóa ruleset trong giao dịch Git. Giữ nguyên chính sách trong lúc duyệt và ghi.

## Kiểm thử

- RED tại `67c48cb` với `KeyError: bypass_actors` và 4 ca chưa có mô-đun mới. GREEN với `GIT_ALLOW_PROTOCOL=file python3 -B -m unittest discover -s tests/main_sync`, 33/33 trên từng bản Python 3.12, 3.13, 3.15. Chỉ dùng remote tạm. Actionlint đạt.
- GET trực tiếp với `python3.13 -B -m deploy.verify_main_rules --check-locked` xác nhận bốn khóa còn nguyên. Phiên bản public và chủ repo khớp. Lượt đã hoàn tất bị từ chối. Không cấp ngoại lệ, không thử ghi main hoặc tạo tag thật.
- Frontend `npm ci --offline --no-audit --no-fund`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 40 bộ. Không nạp dotenv, không đổi UI.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` gồm 10 tệp, 359 dòng thêm, 37 dòng xóa, tổng 396/499.
