Refs #297
Refs #353
Refs #356
Refs #725
Refs #803
Refs #894
Refs #969
Refs #979

## FirstFrame × Mực sau #1019

`docs/muc-g0-candidate-pdf-followup` → `dev` từ `7268a1e83a5754c2c9e80a769e15a5c41b903af2`. Dự toán dưới 220 dòng. Chỉ tài liệu, RED/GREEN không áp dụng.

1. Đề xuất `7268a1e8` cho G0. Chờ xác minh hai image, hai cờ trên từng backend, lịch và quota cho lô 4+2.
2. Thêm bốn chiều kiểm nối nháp cùng v7 và một đối chứng chỉ đổi tài liệu. Giữ 83/83 ở #1017.
3. Tách biên bản P40 trên `3c1f4759` khỏi kế hoạch P41–P43 của #1020. Giữ hai lượt cùng SHA, PDF1–PDF6 và bộ độc lập VI, EN.

Kiểm `git diff --name-only 57e4ead3..7268a1e8` có đúng 17 tệp Markdown. Đối chiếu chính sách và Writer từng SHA, số liệu P40, trạng thái #1020, liên kết và bảng. Giữ bằng chứng lịch sử và ngưỡng cũ.

Từ frontend cách ly, chạy `npm ci --offline` theo lockfile rồi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kỳ vọng tất cả đạt. Từ gốc, kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Chỉ bàn giao Markdown.

G0 và G1 chưa đạt. G2, G8a và pilot chưa mở. Không chạy lô staging, gọi model hoặc đổi cờ.
