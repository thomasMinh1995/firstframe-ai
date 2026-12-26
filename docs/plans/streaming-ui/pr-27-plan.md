# [Streaming UI 27] [P1] Benchmark và tối ưu TTFE của Writer

Refs #822

Tiếp nối #820 sau #821. Nhánh dự kiến `fix/stream-writer-ttfe` vào `dev`.

## Tiêu chí nghiệm thu

- Đo v1/v2 cùng đầu vào Writer, tối thiểu 30 mẫu mỗi cấu hình sau làm nóng. Tách thời điểm meta, sự kiện nghiệp vụ đầu, dữ liệu có sẵn, đọc và hoàn tất. Kiểm số POST, số lần gọi và lỗi.
- Khoanh vùng chi phí từ gửi đến sự kiện đầu và tối ưu khi có bằng chứng. Không đổi định nghĩa TTFE, không đưa tiến độ giả, không làm yếu quyền hay chống trùng.
- Báo p50/p95 trước và sau. Theo PR 25, p95 TTFE và tổng tăng tối đa 10%, mục tiêu giảm ít nhất 20% thời gian đến khi đọc với preview. Ghi rõ chỉ số chưa đạt và phần chưa đo với Vertex.

Giữ riêng bằng chứng fixture và staging. Không thay đổi production, hạn mức hoặc gọi dịch vụ trả phí ngoài quyền đã cấp.

Nền dự kiến `b99edb2dfe62fb366508733586d455e29eee87ea` sau #821. Kiểm lại origin/dev khi bắt đầu. PR 27 dự kiến 210 dòng, tối đa 499. PR 27 và 28 độc lập.

Dùng SI-03 và Chrome 1280 px với một lượt làm nóng, 30 lượt liên tiếp mỗi chế độ trên máy QA. Đo trong fixture trước khi đổi hành vi. Chạy `node tests/stream-metrics.browser.cjs 30 writing` ở v1 và v2. Dùng Writer đồng bộ cho SI, tách preview có giữ đuôi và phép đo proxy. Chạy `python -m pytest -q tests/test_stream_protocol.py` kiểm checkpoint Writer v2 và tránh cửa sổ đã nhận lượt nhưng chưa có dữ liệu. Đỏ khi có hai giao dịch rời, xanh khi ghi nguyên tử. Giữ kiểm quyền, phiên bản, hủy, phát lại và rollback. Chạy hồi quy backend, SI, mobile 320/390, frontend và diff.

## Kiểm tra TTFE trên SI-03

Chrome 159, 1280 × 900, giảm chuyển động. Python 3.14 với SQLite tạm, Node 24, Next build local trên 3055, fixture SI-03 trên 8055. Gắn cùng bộ đo vào nền trước khi sửa hành vi. Chạy `node tests/stream-metrics.browser.cjs 30 writing` với cờ tắt rồi bật v2, preview, Dừng, khôi phục và structured stream theo [PR 25](../../testing/streaming-rollout.md). Đảo thứ tự sau sửa. Mỗi cấu hình loại một lượt làm nóng. Mỗi mẫu khớp một POST ghi nhận ở ASGI và một lần gọi provider giả. Một lần khởi động v2 gặp ECONNREFUSED trước khi có mẫu, đã chờ fixture sẵn sàng và chạy lại.

Đơn vị ms, p50/p95 theo thứ hạng làm tròn lên. Hai cột server tính từ ASGI nhận POST đến lúc chuyển khung cho hàm send. Bốn cột còn lại tính từ lúc trình duyệt gửi. TTFE bỏ meta và heartbeat. Writer SI trả đồng bộ, cần mở phương án để đọc.

| Bản | Server meta | Server sự kiện đầu | TTFE | Sẵn sàng | Đọc | Tổng |
|---|---|---|---|---|---|---|
| Nền v1 | — | 8,5/24,8 | 44,4/95,4 | 96/228,2 | 209/369 | 96,2/228,4 |
| Nền v2 | 28,6/46,5 | 28,7/46,9 | 47,5/83,6 | 73,9/111,4 | 180,3/211,3 | 73,9/111,5 |
| Sau sửa v2 | 17,1/30 | 17,3/30,3 | 30,6/60,4 | 48,6/76,5 | 164,3/197,4 | 48,7/76,6 |
| Đối chứng v1 sau sửa | — | 1,3/5,9 | 18,5/42,7 | 43,3/80,4 | 163,6/197,8 | 43,3/80,4 |

120/120 lượt thành công. P95 TTFE của v2 sau sửa cao hơn v1 41,5%, ngoài ngưỡng 10%. Tổng đạt. V1 cũng dao động mạnh dù không đổi mã xử lý, nên chưa thể quy mức giảm theo thời gian cho thay đổi này. Máy có chạy một số kiểm tra khác trong lúc đo nền. Không trừ hai phân vị để ước lượng thời gian mạng.

V1 báo bắt đầu lấy nguồn trước khi đọc dự án. V2 kiểm quyền, nguồn, chống trùng và ghi checkpoint trước meta. Nếu yêu cầu preview, máy chủ còn chờ quyết định hỗ trợ preview khi chuẩn bị yêu cầu Writer. Phân vị meta và sự kiện đầu phía server gần nhau. Ưu tiên đo chi phí chuẩn bị trước meta trong lần sau. Giữ các điều kiện xác thực và thương lượng preview. PR này gộp hai lần ghi SQLite thành một giao dịch và chuyển tiếp mốc lưu thành công cho trình đọc mới gắn. Nếu lưu lỗi, không giữ claim rời. Không báo mốc mới khi phát lại kết quả cũ.

## Đối chứng xem sớm trên Vải đầu mùa

Chạy trực tiếp `assistant_preview_fixture.py` ở 8034, UI ở 3034 với cờ bật. Dùng bản chạy tạm của `tests/streaming-rollout.browser.cjs` chỉ lấy hai nhóm timed-v1 và timed, thêm cột available. Không dùng Caddy hay tài khoản Google trong lượt này, bỏ giãn cách riêng cho proxy. Giữ đuôi 650 ms trên cả hai đường, đảo thứ tự sau từng cặp. Loại một cặp làm nóng. Bản v1 mở phương án ngay khi sẵn sàng, v2 đọc trực tiếp trong Trợ lý.

| Đường | TTFE | Sẵn sàng | Đọc | Tổng |
|---|---|---|---|---|
| v1 | 23,6/51,7 | 694,6/719,3 | 899,1/926,4 | 695/719,5 |
| v2 | 33,6/48,3 | 38,8/59,2 | 49,7/63,6 | 703,2/725,9 |

60/60 đạt, mỗi mẫu một POST và một lần gọi Writer, bản gốc và lựa chọn PDF giữ nguyên. P95 đọc sớm giảm 93,1%, tổng tăng 0,9% và TTFE nằm trong ngưỡng ở phép đo này. Có tính thao tác mở bản đọc. Chưa xác nhận lại đường qua proxy hoặc Vertex thực tế. Giữ #822 mở vì TTFE của SI vẫn vượt ngưỡng. Không thay đổi quyết định phát hành.
