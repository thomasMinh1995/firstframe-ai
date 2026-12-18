# Cho tác giả biết tiếng trước khi yêu cầu AI

Closes #585

Giai đoạn 2 · [Công việc 33](giai-doan-2.md) · `feat/writing-target-preview` → `dev` · nền thực hiện `913b34101061d2ade7b6bb761143216959fa0b83` · sau PR 09, 18, 21, 31, 32 · dự toán 415 dòng.

Hiện lựa chọn, tiếng sẽ dùng hoặc trạng thái cần chọn theo từng nguồn. Phân biệt đang lưu và đã lưu, chỉ báo đích mới khi máy chủ xác nhận. Giữ cảnh báo nguồn cũ, cho quay đúng trường. Không tạo thêm bộ chọn trong mỗi màn. Phạm vi chính gồm projectsApi.ts, sceneTypes.ts, screenplayTypes.ts, Workspace.tsx, sourceChanges.ts, DraftRunPanel.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — F · source-changes.cjs, autosave.cjs, B · writing-language.browser.cjs mới, clarification-language-recovery.browser.cjs.
- **RED dự kiến** — Với dàn cảnh Việt và dự án vừa đổi sang Anh, tác giả không biết lượt viết tiếp dùng tiếng nào.
- **GREEN cần đạt** — Dòng nhắc và request thực khớp. Lưu lỗi giữ sửa, không gửi bằng lựa chọn cũ. Đổi giao diện chỉ dịch lời nhắc. Khi thiếu dữ liệu hiển thị trạng thái chưa xác định.
- [x] RED trên 31cb414, trình duyệt chờ dự báo không có và bộ đọc nhận cả `auto` làm kết quả. GREEN qua 45 suite gồm autosave, đổi nguồn, metadata sai và đích thay giữa checkpoint với kết quả. Chrome kiểm thao tác lưu chậm, lỗi 409 rồi bấm làm rõ không gửi AI, cảnh theo ý tưởng cũ, tiếng bản đang đọc và bản nháp. Đã đọc dữ liệu API trước và sau nâng cấp, so thứ tự focus cùng ảnh ở 320, 390 và 1440 px. Kiểm khôi phục khi bật và tắt lựa chọn giao diện, kiểm ngữ cảnh kịch bản. Phát hiện thanh lưu che trường sau lỗi ở 1440 px. Đo lại 3 lần, đầu ô cách đáy thanh 12 px. Kiểm cả hai mép cùng tâm ô. Cập nhật nền fa60c67 chỉ đổi triển khai staging và tài liệu, không trùng 20 tệp. Đối chiếu lại lỗi nhận đích sai của bộ đọc cũ, giữ nguyên toàn bộ bản sửa và chạy lại các kiểm tra.
- [x] Đã cập nhật cùng #602 trên 913b341 sau khi CI trước qua cả 4 job. Giải quyết đúng một dòng xung đột cuộn và đối chiếu các dòng còn lại. Chạy lại cả hai chế độ, thêm onboarding-seven-steps.browser.cjs kiểm mở lại nháp đang dở, giữ phím tiếp tục cùng tiêu đề.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Kiểm thêm writing-language.browser.cjs clarification-language-recovery.browser.cjs. Tổng +293 / −39. Xem SHA và kiểm tra CI tại PR.
