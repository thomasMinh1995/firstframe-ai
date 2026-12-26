# Streaming UI 23 · Theo dõi lại lượt đã lưu
P1 · `feat/stream-recovery-snapshot` → `dev` tại `1e9a9eb35eb4284c002ef7a7df5527f9f99ac90f` · Sau 06, 09, 10, 21 · Dự kiến 445 dòng.
Closes #814

GET trạng thái với `snapshot=true` đối chiếu mã lượt, chủ dự án, cảnh, bản nguồn và phiên bản đã lưu. GET events v2 gửi trạng thái hiện tại rồi theo dõi thay đổi, chỉ bật `FIRSTFRAME_STREAM_RECOVERY=true` khi QA. Không phát lại preview, tự tạo lượt, lưu prompt hoặc ghi đè dự án. Giữ GET cũ và hai phiên bản của luồng nháp khi tắt cờ.
Chạy `python -m pytest -q tests/test_stream_recovery.py` trước sửa và sau sửa. Cần thấy thiếu snapshot khi mất terminal và khởi động lại, sau đó đọc đúng kết quả, một lần gọi giả. Kiểm lease, race, quyền, dừng, nhiều tab, Story plan, nháp, lưu trữ và các route liên quan bằng SQLite tạm, tắt dotenv.
Kiểm frontend theo lockfile với typecheck, lint, test, build, kiểm diff và Chrome SI, mobile. Đối chiếu GitHub, CI, squash sau nghiệm thu.
