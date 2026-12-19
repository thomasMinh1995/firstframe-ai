# Góp ý cảnh và phương án sửa có căn cứ

Closes #592

Giai đoạn 2 · [Công việc 40](giai-doan-2.md) · `fix/bilingual-scene-review` → `dev` · nền thực hiện `890399524e02d1b7bbc2dcebce2ec735a1f0fa4e` · sau PR 34, 36, 38 · dự toán 420 dòng.

Kiểm đường theo đoạn và theo nhóm cảnh. Giữ câu nhận xét được tạo từ PRESENTATION theo tiếng sáng tác, phần nhãn và thao tác theo UI. Khoá nguồn trích dẫn khi chuyển sang sửa. Giữ đường không có nhận xét hợp lệ. Phạm vi chính gồm application/screenplay_review.py, scene_review_batches.py, review_opposition.py, api/routes/screenplay_reviews.py, ScreenplayFeedback.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_review_evidence_selection.py, test_screenplay_review.py, test_gemini_scene_review.py, test_review_quote_target.py, B · screenplay-feedback.browser.cjs.
- **RED dự kiến** — Đổi UI hoặc đổi đích giữa lúc đọc và đề nghị sửa làm nhận xét sai tiếng hay mất liên kết nguồn.
- **GREEN cần đạt** — Không dịch lời trích hoặc ghi đè ghi chú cũ. Đúng người nói, đoạn, ID và ngôn ngữ đích. Sai nguồn vẫn bị từ chối, tác giả chọn giữ nguyên được.
- [x] RED trên 8903995 có 10 ca đầu trượt, thêm 6 ca bỏ sót điều cấm khác tiếng, 8 ca sai phạm vi hoặc câu hỏi và 2 ca đổi người nói hoặc loại khối. GREEN 548 ca backend gồm 63 ca mới. Kiểm riêng 32 ca API với AI giả tới bước này. Chrome đổi UI khi đọc nhận xét, giữ nguyên lời trích và người nói, không ghi thêm. Hai lượt kiểm cách ly pnpm hết giờ khi máy tải cao và gián đoạn, đã chạy lại cùng điều kiện.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Kiểm thêm writing-language.browser.cjs screenplay-feedback.browser.cjs. Tổng +393 / −24. Xem SHA và kiểm tra CI tại PR.
