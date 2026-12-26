Refs #803

## Sửa một lần theo từng cảnh, giữ mốc và phần đã xác minh

Gom yêu cầu nguồn, dẫn chứng, thứ tự và điểm dừng của các cảnh lỗi vào một lượt sửa dàn cảnh. Kiểm lại toàn bản ghép. Dừng khi không đổi, còn lỗi, không đủ căn cứ hoặc chưa có kết quả chắc chắn. Hiển thị gợi ý theo cảnh từ mã an toàn. Đếm riêng lỗi dịch vụ.

[Plan 08](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/target-outline-repair-feedback/docs/plans/family-scene-evidence/plan.md) · `fix/target-outline-repair-feedback` → `dev` · nền `2ccd441fe411559bf4f0580e844da3f14f017902` · dự toán 499 dòng.

## Kiểm chứng

- Trong `backend`, chạy `python -m pytest -q tests/test_targeted_outline_repair.py` trước và sau thay đổi. RED thiếu phản hồi gộp hoặc phát sinh lần sửa thừa. GREEN một lượt có đủ căn cứ, không tự sửa khi chưa rõ, vẫn kiểm đúng cảnh và điểm dừng sau khi ghép.
- Kiểm thêm `python -m pytest -q tests/test_retry_scene_cut.py tests/test_draft_outline_status.py` và toàn bộ backend. Thử gián đoạn, 503, kết quả chưa rõ và hai lỗi cùng cảnh.

- Checkout cách ly, SQLite tạm, không nạp dotenv. Frontend dùng lockfile, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Head đã kiểm `___HEAD___` · tổng thêm và xóa ___DIFF___/499. ___TESTS___
- ___GATE___
