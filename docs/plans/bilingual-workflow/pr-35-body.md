# Làm rõ và lập khung theo đích, giữ chi tiết nguồn

Closes #587

Giai đoạn 2 · [Công việc 35](giai-doan-2.md) · `fix/bilingual-mentor-planner` → `dev` · nền thực hiện `___` · sau PR 30, 34 · dự toán 475 dòng.

Đưa đích lên đầu, tách chỉ dẫn khỏi dữ liệu. Hướng dẫn giữ tên, vật, hành động, quan hệ và phủ định ở mọi bước. Không dùng bản tóm tắt thay ý tưởng gốc. Kiểm câu hỏi mới, tóm tắt, tựa và các phần trước khi lưu checkpoint. Phạm vi chính gồm application/workflow.py, prompt_loader.py, story_turns.py, story_mentor_prompt.md, story_planner_prompt.md và biến thể Qwen.

- Kiểm thử theo [quy ước](giai-doan-1.md) — P · test_generate_workflow.py, test_reference_isolation.py, test_qwen_prompt_profile.py, test_plan_content_checkpoint.py, test_family_story_turns.py.
- **RED dự kiến** — Tóm tắt hoặc logline sai tiếng vẫn được lưu, phần tên do tác giả chốt bị dịch hoặc quy tắc Việt lấn sang Anh.
- **GREEN cần đạt** — Giữ tiêu đề đã chốt, thuật ngữ và trích nguyên văn. Sai tiếng rõ ràng không thay thế nội dung. Kiểm nghĩa bằng ca L1 và ca khác ngoài mẫu. Không mã hoá tên quả vào prompt.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
