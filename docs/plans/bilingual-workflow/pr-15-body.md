# Gợi ý và góp ý dàn cảnh

Closes #548

Giai đoạn 1 · [Công việc 15](giai-doan-1.md) · `feat/bilingual-scene-ideas` → `dev` · nền thực hiện `0f24fdcdb420f560bc05d598bf452ccd0fbb9298` · sau PR 14 · dự toán 415 dòng.

Dịch gợi ý danh sách, thêm, phát triển, dàn dựng, trạng thái không rõ và nguồn đã đổi. Dùng loại trường để định dạng nguồn, giữ nguyên câu trích. Bổ sung mã lỗi nghiệp vụ của cảnh. Phạm vi chính gồm SceneSuggestions.tsx, SceneStagingSuggestions.tsx, sceneTypes.ts, api/routes/projects.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — B · scene-suggestions.browser.cjs, scene-staging.browser.cjs, P · test_scene_suggestions.py, test_scene_staging.py.
- **RED dự kiến** — Nhãn đang chờ, lý do thất bại hoặc nguồn gợi ý hiển thị sai tiếng.
- **GREEN cần đạt** — Đổi UI khi chờ hoặc chỉnh xem trước không gửi thêm, không nhận nhầm và không đổi văn bản gợi ý.
- [x] RED đề xuất danh sách khi đã có cảnh trả invalid_request. GREEN 34 ca backend về gợi ý cảnh, dàn dựng và mã lỗi, `scene-contract.cjs` so khớp nguồn qua ID và giữ nguyên câu hỏi trùng nhãn hệ thống. Kiểm cả kế thừa HTTPException để stream FastAPI giữ mã riêng và detail thay vì chuyển sang lỗi chung.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. Đã chạy toàn bộ `python -m pytest -q` trong backend với SQLite tạm. Tổng +247 / −80. Xem SHA và kiểm tra CI tại PR.
