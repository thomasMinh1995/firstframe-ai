# Góp ý cảnh và phương án sửa có căn cứ

Closes #592

Giai đoạn 2 · [Công việc 40](giai-doan-2.md) · `fix/bilingual-scene-review` → `dev` · nền thực hiện `___` · sau PR 34, 36, 38 · dự toán 420 dòng.

Kiểm đường theo đoạn và theo nhóm cảnh. Giữ câu nhận xét được tạo từ PRESENTATION theo tiếng sáng tác, phần nhãn và thao tác theo UI. Khoá nguồn trích dẫn khi chuyển sang sửa. Giữ đường không có nhận xét hợp lệ. Phạm vi chính gồm application/screenplay_review.py, scene_review_batches.py, review_opposition.py, api/routes/screenplay_reviews.py, ScreenplayFeedback.tsx.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_review_evidence_selection.py, test_screenplay_review.py, test_gemini_scene_review.py, test_review_quote_target.py, B · screenplay-feedback.browser.cjs.
- **RED dự kiến** — Đổi UI hoặc đổi đích giữa lúc đọc và đề nghị sửa làm nhận xét sai tiếng hay mất liên kết nguồn.
- **GREEN cần đạt** — Không dịch lời trích hoặc ghi đè ghi chú cũ. Đúng người nói, đoạn, ID và ngôn ngữ đích. Sai nguồn vẫn bị từ chối, tác giả chọn giữ nguyên được.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
