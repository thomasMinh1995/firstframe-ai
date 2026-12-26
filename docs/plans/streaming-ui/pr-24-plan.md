# Streaming UI 24 · Khôi phục trong Workspace
P1 · `feat/workspace-stream-recovery` → dev `8dae3300d90aaf228584dd1fbabbab456dda939b` · Sau 08, 11, 16, 22, 23 · 450 dòng dự kiến.
Closes #815

Chỉ giữ mã lượt và khóa nguồn trong tab. Tra GET sau 1, 2, 4 giây, chỉ theo dõi lại đúng lượt. Dừng khi hết quyền, rời dự án hoặc có kết quả. Cho kiểm tra lại thủ công, đọc riêng kết quả từ nguồn đã lưu, giữ nguyên bản đang viết và vị trí cảnh. Nháp dùng bộ đọc hiện tại. Cờ QA NEXT_PUBLIC_STREAM_RECOVERY=true, FIRSTFRAME_STREAM_RECOVERY=true cùng luồng v2. Đặt NEXT_PUBLIC_STREAM_RECOVERY=manual rồi build để chỉ kiểm thủ công.
Chạy node tests/stream-recovery.browser.cjs với fixture SI và Story plan SI-03, cắt sau commit rồi reload. Trước sửa thiếu lối phục hồi, sau sửa đọc được đúng bản mà không lặp POST. Kiểm mất mạng, dừng, hai tab, phản hồi muộn, sửa cục bộ, VI/EN, bàn phím và focus ở 320/390/desktop. Dùng nhãn, màu và chữ Workspace.
Kiểm stream-recovery.cjs qua pnpm test, typecheck, lint, build, Chrome, mobile, ma trận SI, diff và CI. Dữ liệu tạm, provider giả. Giữ nháp.
