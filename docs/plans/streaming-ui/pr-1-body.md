# PR 1 · Đếm số đoạn đã kiểm tra khi góp ý

P0 · `feat/review-excerpt-progress` → `dev` · 375 dòng dự kiến · Độc lập · [Bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/review-excerpt-progress/docs/plans/streaming-ui/pr-1-plan.md)

Đếm các trích đoạn trong `targets` sau khi `screenplay_review.py` tách nội dung. Mở rộng `progress.py` và `projectsApi.ts` bằng hai trường tùy chọn `completed_excerpts`, `total_excerpts`. Nối `Workspace.tsx` → `SceneProgress.tsx` và `writerCopy.ts`, giữ số khi stage lặp.

- [x] Chỉ cộng sau khi cả nhóm qua kiểm tra. Fixture 23 đoạn chia 20 + 3 cho 0/23 → 20/23 → 23/23. Provider từng đoạn tăng từng đơn vị. Lỗi nhóm cuối giữ 20/23.
- [x] 23/23 chuyển sang Đang tổng hợp rồi Đang lưu. Chỉ `result` đã lưu mới mở góp ý. Ưu tiên mâu thuẫn với ý đồ tác giả, giữ bằng chứng và giới hạn sáu góp ý. Chưa công bố góp ý tạm.
- [x] Dữ liệu thiếu, âm, lùi hoặc vượt tổng không tạo con số sai. Bản cũ vẫn hiện bước. Đổi cảnh, thu gọn hay chuyển Việt/Anh giữ đúng lượt và số.

## Kiểm thử

- Đỏ tại dev `44de81f159`. Ba ca pytest thiếu số đếm, callback trong progress.cjs nhận undefined.
- Xanh cùng ca. 74 ca backend, 47 bộ frontend, typecheck, lint, build và diff check. Dùng SQLite tạm và provider giả.
- Chrome đạt 56/56 ca mobile. Thử thêm số đếm, bàn phím, chuyển cảnh và đổi ngôn ngữ trực tiếp tại 320, 390, 1440 px. Đã kiểm tương phản chữ, nút và focus.
- Giao thức cũ tiếp tục hiện nhãn bước khi thiếu số đếm. Không đổi số lần gọi model.

Tổng 161 dòng thêm và xóa.

Closes #686
