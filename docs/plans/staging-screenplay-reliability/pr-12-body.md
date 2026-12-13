Closes #357

## Ngăn lời nhắc dàn cảnh và chỉ dẫn lọt vào phần diễn

- `fix/keep-outline-directions-out-of-performed-actions` → dev ở SHA `c10ace5d043fff44257c3da766f49ba75e8e48cb`, dự toán 435 dòng. Thực tế 286 dòng.
- Tách cử chỉ của người nói ra khỏi cụm “cất tiếng hỏi” hoặc “cất lời nói”. Giữ người, động tác và câu chốt đã được tác giả duyệt. Chặn đổi chủ thể, phủ định, người nhận không khớp, hành động xen trong lời dẫn. Chỉ ghép câu nguyên văn khi ý của lời dẫn rõ ràng.
- Chặn lời nhắc đánh số cảnh ở phần diễn. Không tự xóa nội dung có thể chứa hành động. Dùng bộ kiểm chung cho lần sinh lại, trường hợp giữ nguyên cảnh đã đúng và lúc tạo kịch bản từ một dàn cảnh lưu sẵn.
- RED trên dev với `cd backend && python -m pytest -p no:cacheprovider -q -rs tests/test_outline_direction_handoff.py` có 72 lỗi và 23 đạt. Lời nhắc lọt tới Writer, lời dẫn hợp lệ bị từ chối hoặc còn cụm từ thừa. GREEN cùng lệnh 95/95. Tổng nhóm liên quan 884/884.
- Phát lại trên máy sáu bộ phản hồi c10ace5. Ở ca đầu, yêu cầu 5 đủ điều kiện chuyển sang kiểm mà không cần sinh lại. Giữ động tác nhìn và một câu kết. Nếu dùng bản cũ có chỉ dẫn thì chặn ở cảnh 2. Dừng trước lần gọi kiểm mới, không tính vào điểm staging. Theo dõi lượt sinh mới ở #385.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2098, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.
