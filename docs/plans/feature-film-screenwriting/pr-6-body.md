Refs #353
Refs #979
Refs #803
Refs #894
Refs #980

## Đồng bộ G0, P38 và tour nền sau #978

- G0 tách đổi prompt cùng chính sách với đổi chính sách sửa ở #975. Kiểm nháp cũ, Writer và Critic theo cấu hình thực chạy.
- G1 thêm P38 vào hồi quy trước tạo và lượt toàn trình trên cùng SHA. Giữ P39 và P40 là cải tiến riêng.
- G8a chờ G2 phần đọc và kiểm chuyển tiếp giữa tour Workspace với mẫu độc lập. Giữ nguyên U1–U6.

## Kiểm tra

`docs/muc-scene-p38-tour` → `dev` tại `9741b083b83d15d754a0d14c62f2067b38a541bd`. Dự toán dưới 350 dòng. Chỉ Markdown. RED/GREEN không áp dụng.
Kiểm liên kết, bảng, mốc theo SHA, ngưỡng PDF, số liệu P31 và các ca U1–U6. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend, kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
Không gọi model, đổi cờ hoặc chạy nghiệm thu staging. G0 và G1 chưa đạt. Chưa mở G2, G8a hoặc pilot.
