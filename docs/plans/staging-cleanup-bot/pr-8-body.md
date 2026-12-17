## Task 05 · Bảo trì staging mỗi 6 giờ

Closes #495

Nhánh `feat/staging-cleanup-systemd-timer` → `dev`, sau #494 thuộc #428.

- Chạy systemd lúc 03, 09, 15, 21 giờ Việt Nam, có chạy bù. Dùng lại khóa, sổ, mode và chính sách giữ ba bản. Gắn UID, thư mục SCP và digest công cụ với phiên bản đã phục vụ. Từ chối khi thiếu bằng chứng, hoãn nếu bận, tránh dọn lặp cùng mốc.
- Script cài unit sau deploy chỉ dùng bản trên dev, yêu cầu lịch Actions tắt và dry-run đạt. Bật timer là thao tác riêng theo hướng dẫn trong deploy/staging/README.md. Chưa cài lên VM, không đổi WIF, quyền dọn hay main. Nghiệm thu 24 giờ thuộc Task 06.

### Kiểm chứng

- RED trên `39eda98a7af91d2be42fa3d032d700be6974f707` với `python3 -m unittest discover -s deploy/staging/tests -p test_timer.py -v`. Cả 8 test lỗi vì thiếu unit, script cài, dữ liệu trong sổ và lệnh timer.
- GREEN cùng lệnh đạt 8/8 ban đầu và 9/9 sau review trên macOS và Docker Debian không mạng. Đạt systemd-analyze verify, calendar, Bash, ShellCheck và thử cài lặp trên hệ thống tệp tạm với dry-run và daemon-reload mô phỏng. Trên VM chỉ đọc thông tin và kiểm giờ hẹn bằng systemd-analyze.
- `python3 -m unittest discover -s deploy/staging/tests` đạt 73, 1 ca Docker dành cho Actions. `python3 -m unittest discover -s tests/main_sync` đạt 25. Checkout riêng, tắt dotenv, không dùng DB thật.
- Frontend đạt `npm ci --offline --no-audit --no-fund` và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với 40 bộ test.
- `git diff --check origin/dev...HEAD` đạt. Tổng diff 406 dòng trên 8 tệp (401 thêm, 5 xóa).

Tự review tại `323349d` phát hiện dry-run thiếu tên ứng viên. Hai ca kiểm thử đã chuyển từ đỏ sang xanh khi bổ sung candidate_names riêng cho dry-run. Kiểm lại 9 test timer và cài lặp trên Linux.
