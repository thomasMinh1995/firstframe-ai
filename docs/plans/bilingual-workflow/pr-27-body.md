# Kiểm đủ giao diện và mở bộ chọn

Closes #577

Giai đoạn 1 · [Công việc 27](giai-doan-1.md) · `feat/release-ui-language` → `dev` · nền thực hiện `72f7db34482060739f77890b53f165d46ad5de89` · sau PR 02–26 · dự toán 440 dòng.

Đối chiếu danh mục, kiểm UI hai chiều, nhãn trợ năng, trạng thái trống và các lỗi khôi phục. Đưa kiểm thử trình duyệt vào CI. Truyền `NEXT_PUBLIC_ENABLE_UI_LANGUAGE` qua đối số bản dựng và ghi rõ cách bật, tắt bằng bản dựng mới. Không mở rộng cam kết về chất lượng AI. Phạm vi chính gồm scripts/test.cjs, tests/ui-catalog.cjs, tests/ui-language.browser.cjs, checks.yml, compose.staging.yaml, deploy/staging/frontend.Dockerfile, DESIGN.md, README.md.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · ui-catalog.cjs, B · ui-language.browser.cjs, ui-tools.browser.cjs, M.
- **RED dự kiến** — Bỏ thử một khoá hoặc một tham số thì kiểm tra chưa phát hiện, hoặc đổi tiếng xuyên hành trình làm thay đổi request.
- **GREEN cần đạt** — Thiếu khoá và tham số sai đều bị phát hiện. Đạt G1 về màn hình, dữ liệu, bàn phím và cache. Tắt cờ trả UI Việt, không ghi đè lựa chọn sáng tác.
- [x] RED phát hiện “Xem cạnh bản thảo” còn tiếng Việt, dòng viết đầu bị khuất trên màn hình 320 px và thứ tự Tab bị gián đoạn. GREEN 22 danh mục với 1.786 nhãn bao gồm tour của #525, có kiểm tra âm cho khoá và tham số. Thử 6 bước × auto, vi, en ở 320/390/1440, thư viện, bộ nhớ tạm khi chặn cookie, lỗi nhập và focus khôi phục. Bản tắt giữ cookie EN và tiếng sáng tác EN nhưng hiện UI Việt. 43 bộ frontend, Google giả lập 320/390/768/1440, 16 kịch bản trình duyệt CI ở bản tắt, Docker Compose thử proxy EN → VI → EN, 74 ca staging (bỏ qua 1) và 4.178 ca backend đạt (bỏ qua 1). Chỉ bật mặc định ở bản dựng staging.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Đã chạy toàn bộ `python -m pytest -q` trong backend với SQLite tạm. Khắc phục CI tại 320 × 740. Chuyển gợi ý xuống dưới ô viết và thao tác làm rõ khi bật bộ chọn, giữ aria-describedby. Google giả lập, 43 bộ frontend và 52 ca mobile đều đạt khi chạy lại. Tổng +353 / −46. Xem SHA và kiểm tra CI tại PR.
