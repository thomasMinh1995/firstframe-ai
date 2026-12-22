# Streaming UI 01 · Số đoạn đã kiểm tra

Tính năng `feat/review-excerpt-progress` → `dev` tại `44de81f159d19a5b47e037cb072e49d753b66286` · [#686](https://github.com/thomasMinh1995/firstframe-ai/issues/686). Độc lập. [Phạm vi và tiêu chí](pr-1-body.md). Dự toán 375 dòng. Trần 499 dòng thêm và xóa.

Kiểm nhóm Gemini 20 + 3, từng đoạn, nhóm lỗi, NDJSON thiếu hoặc lùi số và hiển thị khi thu gọn. Mở rộng tiến độ rồi nối Trợ lý, giữ nhãn cũ khi chưa biết tổng. Từ 0 đoạn đến tổng hợp và lưu đều giữ nguyên bản tác giả. Lỗi cho kiểm tra lại. Dùng kiểu chữ, màu chàm và nền giấy hiện có, thử cảnh bếp Vải đầu mùa và fixture Lá thư ngày mưa.

## Kiểm tra

Dùng clone sạch, SQLite và thư mục QA tạm, tắt dotenv, provider giả. Kiểm đỏ trên SHA nền rồi chạy lại nguyên ca. Chạy typecheck, lint, test, build và diff check. Thử desktop, 320 và 390 px, bàn phím và giảm chuyển động. Đối chiếu diff, tự review và kiểm CI trước bàn giao.

## Kết quả cục bộ

- Đỏ trên `44de81f159` với `python -m pytest -q tests/test_gemini_scene_review.py -k test_review_progress_counts_only_checked_excerpts`. Cả ba ca thiếu bộ đếm, bao gồm khi chặn trước trả nhóm hai. `progress.cjs` nhận toàn undefined thay cho 0, 20 và 23.
- Xanh với `python -m pytest -q tests/test_screenplay_review.py tests/test_gemini_scene_review.py tests/test_screenplay_review_priority.py` (74 ca), `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Không đổi nội dung góp ý hoặc thêm lần gọi AI.
- `pnpm test:browser:screenplay-mobile` đạt 56/56 ca bằng Chrome và SQLite tạm. Kiểm thêm bằng cách giữ các dòng NDJSON thật của fixture ở 1/2 và 2/2 trên cảnh bếp Vải đầu mùa. Màn 320, 390, 1440 px, giảm chuyển động, Enter và Esc khi đóng mở chi tiết, thu gọn rồi mở lại đều giữ số và không tràn.
- Dùng màu có sẵn. Chữ chính #20233d trên #fffdf7 đạt 15,08∶1. Chữ phụ #383e79 trên #eeedf6 đạt 8,48∶1. Focus #5253ac trên nền phụ đạt 5,66∶1. Không thêm nút, viền, trường hoặc chuyển động.
- Bật bộ chọn ngôn ngữ và thử lại ba chiều rộng. Đổi Việt → Anh → Việt ở 1/2 đoạn, qua cảnh 2, mở lại Trợ lý bằng Enter. Thanh tiến độ vẫn gắn cảnh 1, không cho xem góp ý trước khi nhận kết quả cuối.
