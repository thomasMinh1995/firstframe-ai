Closes #357

## Kiểm số vật khi chuyển và thời điểm mời trước hành động

- `fix/check-prop-transfers-and-invitations-before-action` → dev ở `201cfd2485f3b7602f51862bf3625351df16b102`, dự toán 375 dòng. Thực tế 173 dòng.
- Kiểm số vật có sẵn khi hành động chuyển phần từ một vật sang nhiều vật cùng loại. Tính cả vật nguồn. Giữ nguyên thứ tự lời mời ngồi, đúng người được mời và hành động ngay sau lời mời. Không tự sửa lời hoặc thay đạo cụ.
- RED trên 201cfd2 với `python -m pytest -q tests/test_transfer_and_invitation_context.py` có 34 lỗi và 19 đạt. Không phát hiện vượt số vật, dàn cảnh sai không cần sửa, chấp nhận lời mời muộn. GREEN cùng kỳ vọng đạt 53/53. Nhóm kiểm mở rộng đạt 662, gồm luồng API giữ cảnh đúng, nhịp nối và chặn bản lưu sai trước Writer.
- Phát lại sáu dàn cảnh 201cfd2 mà không gọi dịch vụ. Phim 3 giữ nguyên cảnh 1, yêu cầu sửa đúng cảnh 2 câu 3. Kiểm riêng lời mời đã lưu và khối tiếp theo, trước sửa giữ lời mời ngồi sau khi đã ngồi, nay loại đúng. Chưa có đầu ra thay thế. Không tính chẩn đoán này là một lần chạy trên staging.
- Checkout tạm không có dotenv hay DB thật. Chạy với `PYTHON_DOTENV_DISABLED=1`, SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2319, bỏ qua 1 hợp đồng lịch sử, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`. Chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 bộ. Kiểm trình duyệt 320 px và 390 px đạt 48/48. Đã trả hai tệp Next tự sinh về bản gốc. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh. Giữ [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) nháp trong lúc chờ nghiệm thu.
