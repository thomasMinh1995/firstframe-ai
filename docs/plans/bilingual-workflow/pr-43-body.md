# Tự động hoá kiểm tra chéo hai ngôn ngữ

Closes #595

Giai đoạn 2 · [Công việc 43](giai-doan-2.md) · `feat/bilingual-workflow-regression` → `dev` · nền thực hiện `3b735f3bd60b88383852b4e68a3c11b20171b357` · sau PR 27, 29, 42 · dự toán 465 dòng.

Chạy ma trận hai giao diện và ba lựa chọn, thử nguồn đối ngược, dữ liệu cũ và AI bị ngắt. Kiểm UI tách biệt bằng so số lượt, payload, ngữ cảnh, khoá, bản đã nhận và PDF. Chỉ dùng mô hình giả trong CI. Phạm vi chính gồm tests/writing-language.browser.cjs, backend/tests/ui_workspace_fixture.py, checks.yml, bộ kiểm dữ liệu nền.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · ui-catalog.cjs, B · ui-language.browser.cjs, writing-language.browser.cjs, M, P · test_writing_target.py, test_generated_language.py.
- **RED dự kiến** — Bộ CI hiện có chưa phát hiện nếu cố tình dùng lại response_language cho tiến trình hoặc lấy tiếng nguồn cũ khi viết tiếp.
- **GREEN cần đạt** — Ma trận có thể phát hiện cả hai thay đổi sai, đạt đủ trường hợp không có mạng ngoài hay khoá thật. Giữ suite VI và ma trận phiên bản cũ.
- [x] Bản đúng qua trên `3b735f3`. RED trên hai bản sao cố ý lấy tiếng nguồn cũ khi viết tiếp hoặc dùng tiếng sáng tác cho nhãn tiến trình. Bộ kiểm mới bắt được cả hai. Sửa cả bài thử còn đợi bộ chọn khi đã tắt. GREEN 119 ca backend đích, toàn bộ 4.593 ca qua, bỏ qua 1 bộ lịch sử. 46 bộ frontend, 52 ca mobile. 32 cặp ngoại tuyến qua hai đường viết với cờ thử nghiệm bật và tắt. Kiểm 16 tổ hợp giao diện, đổi đích sau khi chọn PDF, bản cũ, lỗi luồng và phản hồi muộn. Chỉ gọi lại khi tác giả yêu cầu. Kiểm nhãn nguồn đổi tiếng mà trích dẫn không đổi, kiểm riêng cả hai bài dàn cảnh khi tắt bộ chọn.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Đã chạy toàn bộ `python -m pytest -q` trong backend với SQLite tạm. Kiểm thêm writing-language.browser.cjs scene-suggestions.browser.cjs scene-staging.browser.cjs. Tổng +401 / −27. Xem SHA và kiểm tra CI tại PR.
