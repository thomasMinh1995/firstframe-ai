# Streaming UI 02 · Thời gian đến nội dung đọc được

Tính năng `feat/stream-first-readable` → `dev` tại `44de81f159d19a5b47e037cb072e49d753b66286` · [#687](https://github.com/thomasMinh1995/firstframe-ai/issues/687). Độc lập. [Phạm vi và tiêu chí](pr-2-body.md). Dự toán 350 dòng. Trần 499 dòng thêm và xóa.

Kiểm bằng đồng hồ giả rồi nối các mốc trên giao diện. Tách nội dung nhìn thấy khỏi phản hồi mạng. Dùng trình thu cục bộ và fixture SI cùng Workspace để đo plan, góp ý, sửa và nháp 2/6 cảnh. Không lưu nội dung hoặc ID. Giữ nguyên bố cục.

## Kiểm tra

Dùng clone sạch, SQLite và thư mục QA tạm, tắt dotenv, provider giả. Kiểm đỏ trên SHA nền rồi chạy lại nguyên ca. Chạy typecheck, lint, test, build và diff check. Thử desktop, 320 và 390 px, bàn phím và giảm chuyển động. Đối chiếu diff, tự review và kiểm CI trước bàn giao.

## Mốc gốc cục bộ

Chrome headless 1280 × 900, giảm chuyển động, build production cùng máy, SQLite và provider giả. Một lượt làm nóng rồi 30 lượt thành công mỗi hàng. Tổng 150 lượt, 0 lỗi, 0 hủy, 0 thiếu mốc bắt buộc. Không có luồng token hoặc meta riêng nên TTFT và thời điểm nhận meta không áp dụng. Mỗi ô thời gian là p50 / p95 tính bằng ms theo hạng gần nhất. Cột cuối là số lần gọi provider mỗi lượt.

| Luồng | Sự kiện đầu | Dữ liệu sẵn sàng | Đọc được | Kết thúc | Lưu → đọc | ± sai số đồng hồ | Lần gọi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Story plan | 19,3 / 20,8 | 19,5 / 21,6 | 47,6 / 50,3 | 87,2 / 93,2 | 36,1 / 38,2 | 1,6 / 3,3 | 2 |
| Góp ý | 18,5 / 34,9 | 36,4 / 119,9 | 114,6 / 265 | 36,4 / 120 | 86,6 / 164,8 | 2,3 / 7 | 1 |
| Viết và sửa | 18,2 / 51,2 | 36 / 108,5 | 114,7 / 225,6 | 36,1 / 108,6 | 86,7 / 131,5 | 1,6 / 4 | 1 |
| Nháp 2 cảnh | 26,8 / 95,3 | 1568,8 / 2315,3 | 1963,2 / 2452 | 3086,3 / 3835,9 | 1912,3 / 2367,8 | 5,9 / 47,6 | 10 |
| Nháp 6 cảnh | 26,1 / 67,5 | 1571,7 / 2382 | 1947,2 / 2480,6 | 3093 / 3901,6 | 1898,4 / 2402,6 | 13,3 / 87,3 | 14 |

- Tính từ lúc gửi. TTFE là progress đầu hoặc phản hồi nhận lượt nháp. Mốc sẵn sàng là checkpoint, dữ liệu nháp có bước plan hoàn tất hoặc kết quả đã lưu. TTFRC lấy ở khung hình đầu có nội dung trong vùng nhìn thấy. Đây là ước lượng bằng requestAnimationFrame, không đo thời gian người dùng đọc.
- Story plan và nháp giữ bước đánh giá đến khi thấy phần mở đầu. Góp ý và Viết và sửa bấm Xem ngay khi được phép, nên có thể thấy nội dung sau khi đã nhận kết quả cuối. Kết thúc tính lúc Workspace xử lý kết quả cuối. Lịch chặn có chủ ý ảnh hưởng số tổng.
- Fixture ghi mốc sau khi lưu. Đồng bộ bằng trung điểm một yêu cầu đọc đồng hồ cục bộ, báo nửa thời gian khứ hồi. Độ trễ p95 lưu → đọc của hai luồng nháp đều vượt mục tiêu 1 giây. Giữ polling để so sánh ở PR 21. Số liệu chỉ mô tả máy QA và lịch phát giả lập.

## Kiểm lại

- Trên dev `44de81f159`, chạy `node tests/stream-metrics.browser.cjs 1 plan` từ frontend với fixture đo. Đỏ vì "Visible plan content has no first-readable measurement". Chạy lại đã xanh khi vẫn giữ bước critic. Đồng hồ giả kiểm 0 → 10 → 50 → 400 → 450 → 900 ms.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8055` và `NEXT_PUBLIC_AUTH_MODE=local`. Đạt 48 bộ frontend. Không đổi giao diện hoặc màu.
- Chạy `python tests/streaming_acceptance_fixture.py` từ backend và `pnpm start -p 3055` từ frontend. Với Playwright và Chrome, chạy lần lượt `node tests/stream-metrics.browser.cjs 30` và `node tests/streaming-acceptance.browser.cjs` từ frontend. Đạt 16/16 ca SI-03. Dùng fixture Workspace và build riêng cho `pnpm test:browser:screenplay-mobile`, đạt 56/56 ca ở 320 và 390 px.
- Chỉ bật khi có mảng `window.__ffStreamMetrics` trên localhost hoặc 127.0.0.1. Bộ đo chỉ lưu mốc, loại thao tác và trạng thái trong bộ nhớ của trang. Đổi trang hoặc tab ẩn trước khi đọc không sinh thời gian đọc bằng 0.
