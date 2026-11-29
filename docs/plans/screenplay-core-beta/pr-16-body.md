# PR 16 — QA-02 kỹ thuật

Diễn tập auth, quota, backup/restore SQLite kèm PNG M3 và kiểm blocker MFLUX trong môi trường cách ly.

- Nhánh: `codex/ff-sb-16-beta-rehearsal`; base: `dev`; merge: **squash**.
- Phụ thuộc: Dev sau PR #149. Tái dùng auth, quota theo dự án và runbook SQLite đã có.
- Phạm vi/dự toán: tối đa 300 dòng; tổng additions + deletions thực: ___ (<500, gồm test/docs/lockfile).
- Hoàn tất khi: Báo cáo từng phần với bằng chứng, trạng thái và blocker. Lỗi cần sửa đi PR riêng.
- RED bắt buộc theo phạm vi: Test tái hiện lỗi mới chỉ vào PR sửa riêng và phải đỏ trên dev; PR chỉ báo cáo ghi N/A.
- Bằng chứng RED trên dev (SHA/lệnh/lỗi hoặc N/A có lý do): ___
- GREEN cùng test/assertions (SHA/lệnh/kết quả): ___
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend: ___
- Auth fixture/staging, sự kiện quota/replay, quyền và PNG nhúng sau restore, trạng thái file/parser/PNG thật: ___
- Môi trường cách ly, không dùng .env/production; quyết định DB áp dụng: ___
- Kết luận theo từng phần và blocker cần xử lý: ___

Closes #___
