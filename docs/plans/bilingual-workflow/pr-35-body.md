# Làm rõ và lập khung theo đích, giữ chi tiết nguồn

Closes #587

Giai đoạn 2 · [Công việc 35](giai-doan-2.md) · `fix/bilingual-mentor-planner` → `dev` · nền thực hiện `a449ae161a91a434ba0e4cfe1387cf66c7b7e7a2` · sau PR 30, 34 · dự toán 475 dòng.

Đưa đích lên đầu, tách chỉ dẫn khỏi dữ liệu. Hướng dẫn giữ tên, vật, hành động, quan hệ và phủ định ở mọi bước. Không dùng bản tóm tắt thay ý tưởng gốc. Kiểm câu hỏi mới, tóm tắt, tựa và các phần trước khi lưu checkpoint. Phạm vi chính gồm application/workflow.py, prompt_loader.py, story_turns.py, story_mentor_prompt.md, story_planner_prompt.md và biến thể Qwen.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_generate_workflow.py, test_reference_isolation.py, test_qwen_prompt_profile.py, test_plan_content_checkpoint.py, test_family_story_turns.py.
- **RED dự kiến** — Tóm tắt hoặc logline sai tiếng vẫn được lưu, phần tên do tác giả chốt bị dịch hoặc quy tắc Việt lấn sang Anh.
- **GREEN cần đạt** — Giữ tiêu đề đã chốt, thuật ngữ và trích nguyên văn. Sai tiếng rõ ràng không thay thế nội dung. Kiểm nghĩa bằng ca L1 và ca khác ngoài mẫu. Không mã hoá tên quả vào prompt.
- [x] RED trên a449ae1, 13 lỗi và 4 ca đã qua. Thêm 2 lỗi biên về hai tựa chưa chốt và phần kết sai tiếng bên cạnh hình ảnh đúng tiếng. GREEN qua 240 ca pytest, gồm 20 ca mới, cấu hình mặc định, Qwen, ghi đè, dữ liệu trộn, điểm cắt, checkpoint, nháp và cờ tắt. Phát lại 2 ca chẩn đoán và 16 lượt L từ B0 không gọi mô hình. Chặn tóm tắt sai tiếng trước khi lưu ở L1 EN→VI, L3 và L4 VI→EN. Chưa đánh giá sinh mới.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Tổng +350 / −16. Xem SHA và kiểm tra CI tại PR.
