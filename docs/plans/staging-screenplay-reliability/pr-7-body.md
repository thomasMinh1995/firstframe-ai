Closes #357

## Phát triển nhịp diễn vừa thời lượng và giữ câu kết đúng một lần

- `fix/keep-playable-reactions-before-final-lines` → dev ở SHA `e920c03147eadfe8d9793490ce2e5e1e38e05455`, dự toán 476 dòng. Thực tế 416 dòng.
- Đợt e920c03 có một PDF. Phần sửa dàn cảnh lặp lời dẫn, Writer bỏ phản ứng trước câu thoại và bước ghép ràng buộc bỏ lý do người kia tới giúp. Chỉ ghép vào lời dẫn cùng chủ thể. Khi lời dẫn mơ hồ hoặc câu kết khiến cảnh vượt 10.000 ký tự, dùng lượt sửa hiện có. Chia chỗ cho phản ứng theo số giây trước từng hành động, giữ người có mặt, xưng hô, im lặng và câu kết. Chỉ đưa lại câu gốc về trở ngại và chuyển từ một sang hai người khi cùng đạo cụ và trạng thái.
- Trước sửa, `python -m pytest -q tests/test_performance_before_dialogue.py` có 44 lỗi và 51 đạt ở SHA trên. Tái hiện lặp dấu hiệu hỏi, bỏ cử chỉ, thiếu thời gian dành cho phản ứng, mất phần vào cảnh hoặc nhận sai người nói.
- Sau sửa đạt 95/95 và 286/286 cùng các ca lân cận. Thử dựng yêu cầu cho 17 cảnh lưu, dài nhất 8.018/12.000 byte. So phần ghép ràng buộc từ sáu brief, chỉ ca thiếu nhịp người thứ hai tới giúp thêm hai câu gốc, phần kết giữ nguyên. Đây là kiểm cục bộ. Còn kiểm chuyển động và đo lại staging sau PR 8 trong [kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/tree/dev/docs/plans/staging-screenplay-reliability). Giữ #385 nháp.
- Trong checkout sạch ở thư mục tạm, xác minh không có dotenv hoặc DB thật, đặt `PYTHON_DOTENV_DISABLED=1`. Dùng SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 1631, bỏ qua 1 hợp đồng cũ chỉ chạy ở e5198db, 7 cảnh báo.
- Frontend dùng `npm ci --prefer-offline --no-audit --no-fund`, sau đó `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 suite. Kiểm trình duyệt 320 và 390 px đạt 48/48. Bỏ hai thay đổi tự sinh của Next. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` trước khi đẩy nhánh.
