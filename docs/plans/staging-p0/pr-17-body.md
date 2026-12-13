Closes #353

## Báo cáo nháp · Chưa đủ điều kiện nghiệm thu

- `evaluation/benchmark-family-films-on-staging` → `dev` ở `7b1e6f72f321e9f93b70603dd10c83ddf0604928`. [Biên bản và bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/evaluation/benchmark-family-films-on-staging/docs/evaluations/staging-family-films-2026-12-13.md) · [Triển khai #404](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49129204005) · [Plan](https://github.com/thomasMinh1995/firstframe-ai/blob/evaluation/benchmark-family-films-on-staging/docs/plans/staging-screenplay-reliability/plan.md).
- Dự toán 476 dòng, thực tế 466 dòng thêm và xóa. RED/GREEN N/A do chỉ cập nhật tài liệu. Tách đợt đầu và ba lần bổ sung khỏi 40 lượt trên bảy bản sửa, gồm 36 lượt đủ sáu đợt và 4 lượt của đợt vừa dừng. Giữ A/B làm hồi quy. Dữ liệu nhận diện, đáp án và tệp riêng không đưa vào Git.
- Dùng hai checksum v1, backend staging với SQLite riêng, không góp ý thủ công. Gemini 3.5 Flash-Lite không gắn billing. Không thay thiết lập web, model hoặc main. Chạy giao diện ở #352 là đợt riêng.

## Ba kết luận cho phiên bản mới nhất

- Kỹ thuật đạt 3/4 phim đã bắt đầu trên `7b1e6f7`. Khớp 46 khối trong ba PDF. 73/73 lần gửi đúng bốn trace và 137 quan sát. Hai lỗi 503 tiếp tục được. Ca 4 bị 429 khi sinh dàn cảnh, hết 500 lượt miễn phí trong ngày nên không gửi A/B. Lần đủ sáu ca trên `03b988b` có hai PDF.
- Liền mạch đạt 2/4. Chiếc cúc áo thiếu việc giữ vạt áo từ Story Plan, điều kiện chỉ ghi ở đáp án. Chậu húng chưa đủ dữ liệu. Đạt sáu mốc đến PDF và hai chưa kiểm. Ở `03b988b`, A/B đủ 5/5 trên đề xuất nhưng sai thứ tự nên chưa có bản áp dụng, Writer và PDF. Không cộng kết quả phát lại vào lần mới.
- Chất lượng có thể đọc được mở, thân và kết ở ba phim. Lần lượt 52–90, 66–107 và 51–84 giây, đều chưa đủ 120–180 giây. 9/14 câu thoại tự chọn còn nguyên văn, cộng hai câu khóa. Đã kiểm riêng việc bỏ câu đáp của Mai sau một cử chỉ.

## Kiểm lại

- #356 kiểm BK-07 riêng bằng Qwen 3.5 9B. Hai lượt đạt 7/7 nhãn và nội dung. Trong bốn phép thử mở rộng còn một nhãn chưa rõ.
- Trên bản đồng bộ dev, không nạp dotenv, bật `PYTHON_DOTENV_DISABLED=1` với SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2.545 ca, bỏ qua một ca lịch sử và có bảy cảnh báo. `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 bộ frontend. Đạt 48/48 kiểm tra 320 và 390 px. Đối chiếu tệp, liên kết, từng khung ảnh, dữ liệu nhạy cảm, `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
- Giữ nháp và để mở #353 cho đến khi đủ 6/6 PDF khớp, A/B 5/5 ở dàn cảnh đã áp dụng, Writer và PDF và đủ căn cứ đánh giá ba phần theo metric v1.
