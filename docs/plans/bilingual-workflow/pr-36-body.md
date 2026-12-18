# Chẩn đoán và sửa góp ý khung truyện

Closes #588

Giai đoạn 2 · [Công việc 36](giai-doan-2.md) · `fix/bilingual-plan-feedback` → `dev` · nền thực hiện `___` · sau PR 29, 34, 35 · dự toán 465 dòng.

Phân tách lỗi schema, trích dẫn, quyết định, đề xuất, ngôn ngữ và provider. Tái hiện hai lần critic thất bại, sửa đúng nguyên nhân đã kiểm chứng. Kiểm hướng dẫn và ví dụ sửa theo đích cho tạo mới và góp ý lại. Không nới điều kiện căn cứ. Phạm vi chính gồm application/workflow.py, revision_review.py, ordered_story_review.py, api/routes/projects.py, card_review và script_critic.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_feedback_language.py, test_plan_recovery.py, test_critic_card_alignment.py, test_story_plan_review_contract.py, test_completed_critic_failures.py.
- **RED dự kiến** — Trạng thái failed không phân biệt nguyên nhân hoặc một lời sửa mới bằng sai tiếng được xem như trích dẫn.
- **GREEN cần đạt** — Giữ khung đã lưu nếu góp ý lỗi. Có mã nguyên nhân an toàn, nhận xét và ví dụ đúng tiếng, trích dẫn khớp đúng mốc. Không tự lập lại khung hay gửi lại AI.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
