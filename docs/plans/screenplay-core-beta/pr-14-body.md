# PR 14 — HA-03 bản xuất

Bổ sung tùy chọn PDF có hình từ snapshot đã chọn; không thay hợp đồng PDF văn bản hiện có.

- Nhánh: `feat/ff-sb-14-illustrated-pdf`; base: `dev`; merge: **squash**.
- Phụ thuộc: PR #145 đã merge. Dùng snapshot chữ và map ID ảnh đã đóng băng.
- Phạm vi/dự toán: tối đa 450 dòng; tổng additions + deletions thực: ___ (<500, gồm test/docs/lockfile).
- Hoàn tất khi: PDF dùng đúng ID đã đóng băng kể cả khi đã giữ ảnh khác. Ảnh thiếu hoặc đã bỏ có ghi chú tại cảnh. Kiểm thoại dài với cụm vừa và vượt vùng in. Export chỉ đọc.
- RED bắt buộc theo phạm vi: Trên dev, query mới chưa trả ảnh và chưa có nút tải tương ứng. GREEN cùng ca API/Chromium, giữ nguyên assertions cũ.
- Bằng chứng RED trên dev (SHA/lệnh/lỗi hoặc N/A có lý do): ___
- GREEN cùng test/assertions (SHA/lệnh/kết quả): ___
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend: ___
- Backend/browser/PDF/model evidence liên quan và giới hạn: ___
- Môi trường cách ly, không dùng .env/production; quyết định DB áp dụng: ___
- Khác biệt người dùng thấy và cách khôi phục khi lỗi: ___

Closes #___
