# Phác hình và cảnh báo ảnh

Closes #558

Giai đoạn 1 · [Công việc 19](giai-doan-1.md) · `feat/bilingual-sketch-panels` → `dev` · nền thực hiện `d110bd06d18f7e66c920b15e557609183fcc4887` · sau PR 15, 16 · dự toán 350 dòng.

Dịch nhãn, mô tả ảnh, trạng thái giữ, đang chờ, mất tệp và khác nguồn. Mã hoá lỗi an toàn. Giữ prompt tạo ảnh và nguồn hình tách khỏi tiếng giao diện. Phạm vi chính gồm SceneSketchPanel.tsx, ScreenplaySketchPanel.tsx, api/routes/scene_sketches.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — B · scene-sketch.browser.cjs, screenplay-image-panel.browser.cjs, P · test_scene_sketches.py.
- **RED dự kiến** — Đổi UI khi ảnh đang tạo hiện lỗi Việt hoặc tạo yêu cầu mới.
- **GREEN cần đạt** — Giữ một yêu cầu, đúng ảnh theo ID, không tải lại vì đổi tiếng. Không giấu bản chữ khi thiếu ảnh.
- [x] RED 3 ca cấu hình, timeout và ảnh lỗi còn trả mã chung. GREEN 33 ca backend về phác hình và prompt, `screenplay-sketch-contract.cjs` xác minh không thay ảnh cũ, dữ liệu nguồn hoặc quyết định giữ ảnh.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3167/8167. Tổng +136 / −53. Xem SHA và kiểm tra CI tại PR.
