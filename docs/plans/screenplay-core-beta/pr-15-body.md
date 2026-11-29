# PR 15 — QA-01

Đọc độc lập hai ca giữ lại, đối chiếu kịch bản trước–sau, đọc vai thoại Việt và chấm ảnh trên đúng snapshot.

- Nhánh: `codex/ff-sb-15-independent-quality`; base: `dev`; merge: **squash**.
- Phụ thuộc: BK-03–BK-07 đã tích hợp. HA-03 hoàn tất bản xuất qua PR #147.
- Phạm vi/dự toán: tối đa 300 dòng; tổng additions + deletions thực: ___ (<500, gồm test/docs/lockfile).
- Hoàn tất khi: Có căn cứ về ca giữ lại, phiếu đọc ẩn nguồn đã khóa và kết quả từng nhóm. Thiếu đầu ra hoặc người đọc ghi Chưa đủ bằng chứng. Lỗi cần sửa đi PR riêng.
- RED bắt buộc theo phạm vi: N/A nếu chỉ báo cáo. Lỗi mới phải có test đỏ trong PR sửa kế tiếp; không đổi kỳ vọng để nhận đạt.
- Bằng chứng RED trên dev (SHA/lệnh/lỗi hoặc N/A có lý do): ___
- GREEN cùng test/assertions (SHA/lệnh/kết quả): ___
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend: ___
- SHA A/B, phiên bản model, ngân sách thực dùng, backend/browser/PDF và vị trí evidence: ___
- Môi trường cách ly, không dùng .env/production; quyết định DB áp dụng: ___
- Nguồn gốc ca giữ lại, kết luận đọc độc lập, phần chưa đủ bằng chứng và việc cần sửa: ___

Closes #___
