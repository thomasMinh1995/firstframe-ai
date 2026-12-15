Closes #353

## Báo cáo nháp · Chưa đủ điều kiện nghiệm thu

- `evaluation/benchmark-family-films-on-staging` → `dev` ở `25be50851d7a2b74676952184f76082a6c2c4948`. [Biên bản và bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/evaluation/benchmark-family-films-on-staging/docs/evaluations/staging-family-films-2026-12-13.md) · [Triển khai #449](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49449495855) · [Plan](https://github.com/thomasMinh1995/firstframe-ai/blob/evaluation/benchmark-family-films-on-staging/docs/plans/staging-screenplay-reliability/plan.md).
- Dự toán 496 dòng, thực tế 495 dòng thêm và xóa. RED/GREEN N/A cho báo cáo. Chạy sáu dự án mới. Tách riêng trace đầu ca 4 khi IAP gián đoạn, không thay đổi phiếu cũ. A/B là hồi quy. Không đưa dữ liệu riêng vào Git.
- Dùng hai checksum v1, backend staging với SQLite riêng, không góp ý thủ công. Gemini 3.5 Flash-Lite không gắn billing. Không thay thiết lập web, model hoặc main. Chạy giao diện ở #352 là đợt riêng.

## Ba kết luận cho phiên bản mới nhất

- Kỹ thuật đạt 2/6 PDF khớp 28 khối, 62/62 yêu cầu đều khớp 139 quan sát. Có trace xuất PDF ở lượt đầu ca 4 nhưng thiếu tệp, ghi riêng. Cả hai lần kiểm billing trước và sau đều tắt.
- Liền mạch v1 đạt 1/6, trượt 3 và chưa xác minh 2. A/B đạt 5/5 mốc ở đề xuất nhưng thiếu bản áp dụng, Writer và PDF. A bị chặn nhầm, B còn sai thứ tự.
- Có mở, thân, kết ở hai kịch bản. Ước lượng 55–94 giây và 45–73 giây, đều dưới mục tiêu. Ca Cúc áo trượt điều kiện giữ vạt theo v1. Ghi nguồn và chấm lại riêng trong #405.

## Kiểm lại

- #356 kiểm ngoại tuyến hai lượt BK-07, mỗi lượt đúng 7/7 nhãn và nội dung. Ngoài bộ đúng 3/4. Ba cảnh báo Gemini ghi riêng. Đạt 50 kiểm thử hồi quy.
- Trên bản đồng bộ dev, không nạp dotenv, bật `PYTHON_DOTENV_DISABLED=1` với SQLite và fixture QA riêng. `python -m pytest -p no:cacheprovider -q -rs` đạt 2.545 ca, bỏ qua một ca lịch sử và có bảy cảnh báo. `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 39 bộ frontend. Đạt 48/48 kiểm tra 320 và 390 px. Đối chiếu tệp, liên kết, từng khung ảnh, dữ liệu nhạy cảm, `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
- Giữ nháp và để mở #353 cho đến khi đủ 6/6 PDF khớp, A/B 5/5 ở dàn cảnh đã áp dụng, Writer và PDF và đủ căn cứ đánh giá ba phần theo metric v1.
