# Chẩn đoán và sửa góp ý khung truyện

Closes #588

Giai đoạn 2 · [Công việc 36](giai-doan-2.md) · `fix/bilingual-plan-feedback` → `dev` · nền thực hiện `d981e09763eeaf5770d48e46753c08b4c4525b24` · sau PR 29, 34, 35 · dự toán 465 dòng.

Phân tách lỗi schema, trích dẫn, quyết định, đề xuất, ngôn ngữ và provider. Tái hiện hai lần critic thất bại, sửa đúng nguyên nhân đã kiểm chứng. Kiểm hướng dẫn và ví dụ sửa theo đích cho tạo mới và góp ý lại. Không nới điều kiện căn cứ. Phạm vi chính gồm application/workflow.py, revision_review.py, ordered_story_review.py, api/routes/projects.py, card_review và script_critic.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_feedback_language.py, test_plan_recovery.py, test_critic_card_alignment.py, test_story_plan_review_contract.py, test_completed_critic_failures.py.
- **RED dự kiến** — Trạng thái failed không phân biệt nguyên nhân hoặc một lời sửa mới bằng sai tiếng được xem như trích dẫn.
- **GREEN cần đạt** — Giữ khung đã lưu nếu góp ý lỗi. Có mã nguyên nhân an toàn, nhận xét và ví dụ đúng tiếng, trích dẫn khớp đúng mốc. Không tự lập lại khung hay gửi lại AI.
- [x] RED trên d981e09 có 18 ca backend trượt và kiểm TypeScript nhận mã sai ở trạng thái pending. GREEN có 523 ca backend, gồm 19 ca mới kiểm cả hai đích, ID ngay khi đọc JSON, timeout, quota, lời mẫu trong ngoặc và góp ý lại. Phát lại hai lần B0 tiếng Việt và Anh ở bước đánh giá sau khi lưu khung đều bị chặn với mã unsafe_suggestion vì suggestion_comparison=mismatch khi có đề xuất. Giữ điều kiện căn cứ, tách hướng dẫn đánh giá trước và sau khi sửa, không gọi lại. Chưa dùng phát lại để kết luận chất lượng sinh mới.
- [x] Rà trên 922ee71 tái hiện hai lần chặn nhầm khi nguyên văn giới hạn khác tiếng có cả chứng cứ và lời dẫn rõ ràng. Đã sửa và chạy lại 526 ca, vẫn chặn nếu gán câu đó cho nhân vật. Kiểm tra chung đã chạy lại.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Tổng +384 / −43. Xem SHA và kiểm tra CI tại PR.
