# Phác hình và cảnh báo ảnh

Closes #___

Giai đoạn 1 · [Công việc 19](giai-doan-1.md) · `feat/bilingual-sketch-panels` → `dev` · nền thực hiện `___` · sau PR 15, 16 · dự toán 350 dòng.

Dịch nhãn, mô tả ảnh, trạng thái giữ, đang chờ, mất tệp và khác nguồn. Mã hoá lỗi an toàn. Giữ prompt tạo ảnh và nguồn hình tách khỏi tiếng giao diện. Phạm vi chính gồm SceneSketchPanel.tsx, ScreenplaySketchPanel.tsx, api/routes/scene_sketches.py.

- Kiểm thử theo [quy ước](giai-doan-1.md) — B · scene-sketch.browser.cjs, screenplay-image-panel.browser.cjs, P · test_scene_sketches.py.
- **RED dự kiến** — Đổi UI khi ảnh đang tạo hiện lỗi Việt hoặc tạo yêu cầu mới.
- **GREEN cần đạt** — Giữ một yêu cầu, đúng ảnh theo ID, không tải lại vì đổi tiếng. Không giấu bản chữ khi thiếu ảnh.
- [ ] Bằng chứng `___` · [kiểm tra chung](plan.md) `___` · thực tế `+___ / −___`, tổng ≤ 499 · tự rà soát và xác nhận CI trên SHA `___`.
