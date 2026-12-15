## Phân bổ giây trên dàn cảnh đã duyệt và kiểm mốc trước Writer

Closes #408

`feat/allocate-time-by-scene-purpose` → dev `2e544e908735a06b99e61de4cda79eccc048adba`. Gộp bước 07 và 08 để cùng kiểm trên bản dàn cảnh được áp dụng. Tách dự kiến trước khi sinh với số giây đã chốt theo ID cảnh. Giữ bản cũ, kiểm cảnh đang nhập, chuỗi hành động và đường nối khi sửa một cảnh.

- SQLite tạm và dotenv tắt. `python -m pytest -q tests/test_scene_allocations.py tests/test_pre_cut.py` trên dev có 31 lỗi và 6 đạt. Sau sửa 37/37 đạt. Cùng các bộ kiểm thời lượng, hành động, trace, cầu nối và hướng dẫn trước Writer có 481 đạt. Kiểm thêm 1.806 tổ hợp 1–6 cảnh với mọi tổng nguyên 120–420 giây.
- Phát lại 3 request cũ cùng đối chứng v1 bằng mã cục bộ. Cả 3 bị chặn. Không cảnh báo sai trên đối chứng. Đã kiểm riêng thứ tự, trường hợp chỉ chuẩn bị và mốc đúng nhưng thiếu thao tác. Có thêm một phát hiện ngoài phiếu gốc về quan sát trước khi di chuyển. Không sửa đáp án. Xem [các ca hồi quy](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/allocate-time-by-scene-purpose/backend/tests/test_pre_cut.py).
- Đã chạy `python -m pytest -q`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và `npm run test:browser:screenplay-mobile`. 39 bộ frontend và 50/50 mobile đạt. Kiểm trace bằng fixture. Đối chiếu Langfuse thật sau khi triển khai.
- Giới hạn diff. Tổng 444 dòng (thêm 425, xóa 19). Đã chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
