# Kiểm đủ giao diện và mở bộ chọn

Closes #___

Giai đoạn 1 · [Công việc 27](giai-doan-1.md) · `feat/release-ui-language` → `dev` · nền thực hiện `___` · sau PR 02–26 · dự toán 440 dòng.

Đối chiếu danh mục, kiểm UI hai chiều, nhãn trợ năng, trạng thái trống và các lỗi khôi phục. Đưa kiểm thử trình duyệt vào CI. Truyền `NEXT_PUBLIC_ENABLE_UI_LANGUAGE` qua đối số bản dựng và ghi rõ cách bật, tắt bằng bản dựng mới. Không mở rộng cam kết về chất lượng AI. Phạm vi chính gồm scripts/test.cjs, tests/ui-catalog.cjs, tests/ui-language.browser.cjs, checks.yml, compose.staging.yaml, deploy/staging/frontend.Dockerfile, DESIGN.md, README.md.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · ui-catalog.cjs, B · ui-language.browser.cjs, ui-tools.browser.cjs, M.
- **RED dự kiến** — Bỏ thử một khoá hoặc một tham số thì kiểm tra chưa phát hiện, hoặc đổi tiếng xuyên hành trình làm thay đổi request.
- **GREEN cần đạt** — Thiếu khoá và tham số sai đều bị phát hiện. Đạt G1 về màn hình, dữ liệu, bàn phím và cache. Tắt cờ trả UI Việt, không ghi đè lựa chọn sáng tác.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
