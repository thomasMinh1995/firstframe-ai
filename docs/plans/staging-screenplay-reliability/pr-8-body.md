Closes #357

## Giữ nhịp nhận ra và kiểm chuyển động trước điểm chạm

- `fix/preserve-reactions-and-check-motion-before-contact` → dev ở SHA `f2737c660781b834cf4942d80845235c75597f0d`, dự toán 448 dòng. Thực tế 453 dòng.
- Giữ nguyên câu tác giả nêu lý do cho hành động kép khi trùng người, vật và trạng thái nối. Chỉ ghép lại phần đầu bị thiếu ở danh sách AI vừa sinh nếu hai nhân vật có mặt, hành động đầu khớp và không có nhịp quan sát cạnh tranh. Không sửa nội dung người dùng đã lưu. Kiểm lại cả bản trước Writer.
- Nhận biết một người cầm vật rồi dịch chính vật đó. Phân biệt đặt xong với đưa tới gần, xử lý tên loại vật và đại từ có nguồn rõ ràng. Giữ kiểm hướng, thứ tự, phủ định, chủ thể và một lần chạm duy nhất. Chỉ xử lý những dạng câu có căn cứ trong tiếng Việt. Không đổi model, schema hay tăng số lần gọi.
- Trước sửa, `python -m pytest -q tests/test_motion_before_contact.py` có 49 lỗi, 68 đạt trên dev. Tái hiện mất nguyên nhân của hành động, báo thiếu chuyển động khi đang cầm vật và bỏ lọt đặt trước khi chạm.
- Sau sửa đạt 117/117 với cùng kỳ vọng và 403/403 cùng nhóm liên quan. Hai ca API đều dùng một lần sinh và một lần kiểm. Đã kiểm lại 17 yêu cầu Writer, tối đa 8.018/12.000 byte. Khi phát lại ứng viên cũ, giữ cảnh một nguyên vẹn, sửa phần nối và điểm chạm ở cảnh hai. Bản cũ sai hướng vẫn bị chặn. Không coi phát lại là nghiệm thu trên staging. Đo sáu ca sau deploy và lưu kết quả ở #385.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1748, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.
