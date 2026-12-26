# [Streaming UI 30] [P2] Độ chính xác lời thoại và chi phí Vertex

Refs #825

Tiếp nối #820 sau #821. Nhánh dự kiến `feat/stream-vertex-quality-cost` vào `dev`.

## Tiêu chí nghiệm thu

- Tạo bộ mẫu kiểm lời thoại nguyên văn, gồm lỗi thêm từ ở Vải đầu mùa. Giữ chủ thể, thứ tự hành động, ý định và nguồn. Tách lỗi sinh nội dung khỏi lỗi hiển thị.
- Khóa model, prompt, bộ ca và rubric trước khi so sánh. Đối soát request, retry, token vào/ra, thời gian, chi phí và đơn vị theo trace, kể cả khi hủy. Ghi rõ độ phủ và dữ liệu thiếu.
- Dry-run bằng fixture trước. Chỉ chạy Vertex khi có ngân sách riêng, không tự tăng quota.

Giữ riêng bằng chứng fixture và staging. Không thay đổi production, hạn mức hoặc gọi dịch vụ trả phí ngoài quyền đã cấp.

Từ origin/dev `879947bcf84676b0a71557c7d9e73ef914004545` sau #826 và #828, vào `dev`. Độc lập với PR 29. Dự toán 380 dòng, tối đa 499.

Tạo bộ ca pytest cách ly so khớp thoại và đối chiếu usage. Đỏ nếu bỏ sót từ thừa hoặc hiểu sai chi phí thiếu, xanh khi báo đúng. Kiểm riêng chất lượng, chi phí và giới hạn bằng chứng.

# Khóa phép đo trước khi chạy

Hai ca phát triển công khai từ README, một lượt mỗi ca cho mỗi SHA. Không có tập xác nhận giữ kín trong PR này. Chỉ chấm hồi quy lời thoại và chuỗi sự kiện đã quy định. Không ngoại suy sang mọi cách diễn đạt đúng nghĩa. Giữ nguyên phiên bản Writer, Vertex, model, cấu hình, mã nguồn mẫu và rubric. Tách câu thoại sai từ Writer khỏi sai lệch giữa Writer và khối đã hiển thị. Mỗi trường so nguyên văn, kể cả dấu, khoảng trắng và thứ tự. Người chấm đối chiếu ý định, điểm dừng và tính liên tục theo đầu vào trước khi kết luận.

Chỉ đọc tệp cục bộ đã lọc. Mỗi lượt ghi danh sách lần gửi theo thứ tự, kể cả lỗi và hủy. Đối chiếu bằng mã thay thế của trace và lần gửi. Thiếu số liệu ở bất kỳ lần nào thì để trống tổng tương ứng. Báo riêng lỗi hạ tầng, độ phủ trace và độ phủ chi phí. Chưa có ngưỡng phát hành cho chi phí hoặc độ trễ. Không log văn bản, mã gốc, bí mật hoặc payload.

Dự toán fixture 0 lần gọi ngoài, 0 token thật, 0 phí mới. Phép đo thật cần phê duyệt riêng cho SHA, cấu hình, số lượt, ngân sách, thời gian và dữ liệu. Không tự thử lại. Không sửa prompt, pipeline hay bật cờ.

## Cách chạy ngoại tuyến

Từ `backend/`, dùng `PYTHON_DOTENV_DISABLED=1`. Lệnh không kết nối provider hoặc Langfuse.

```sh
python -m scripts.stream_vertex_benchmark --fixture
python -m scripts.stream_vertex_benchmark --example > /tmp/ff-example.json
python -m scripts.stream_vertex_benchmark /tmp/ff-example.json
python -m scripts.stream_vertex_benchmark --baseline /tmp/ff-example.json /tmp/ff-example.json
```

- Tệp mẫu cho biết cấu trúc đầu vào. Thay dữ liệu giả bằng dữ liệu đã lọc ở ngoài repo. Chọn `environment=staging`, SHA đầy đủ của bản triển khai và cấu hình thực tế. SHA toàn số 0 dành cho fixture. Kiểm `protocol` trước khi chấm. Mỗi bên có đúng hai ca khi so sánh. Báo cáo lẻ chấp nhận ca chưa chạy. Không thay tham số để ép khớp. Cấu hình staging lúc kiểm là 65.536 token / 16 lần, trần Writer 4.096 token. Đây là cấu hình giới hạn, không phải quyền gọi.
- Dùng `CASES` làm đầu vào chuẩn. `invite` yêu cầu sửa nguyên văn thành lời mời. `thanks` giữ lời cảm ơn ban đầu. Cả hai giữ Huy đặt túi trước khi mẹ kéo ghế, dừng trước câu trả lời. Ghi riêng `generated` từ kết quả Writer và `displayed` từ UI. Chép đúng chữ thoại, tên người nói và danh sách hành động. Đối chiếu phiên bản nguồn, ý định và điểm dừng thủ công rồi gán mã tương ứng, dùng mã khác nếu sai. Bỏ snapshot nếu chưa quan sát. Không lấy bản hiển thị thay cho đầu ra bị thiếu.
- `runs[].attempts` từ nhật ký gửi, ghi trạng thái cuối mỗi lần gửi. `observations` là đối chứng từ trace, nối qua cặp bí danh `trace` và `send` thay cho ID thật. Dùng bí danh riêng cho từng lượt. Với lượt không có đối chứng, giữ lần gửi và bỏ observation. Đối chiếu token đầu vào và đầu ra ứng viên riêng, không tính token suy luận vào số đầu ra. Ghi `cost_usd` dạng chuỗi thập phân và `currency=USD` khi có chứng từ. Thời gian là tổng mili giây của các lần gửi, không phải thời gian chờ UI. Không xem hủy là miễn phí.
- `generation` so Writer với mẫu và `render` so giao diện với Writer. Mảng rỗng là khớp, `null` là chưa chấm. Đạt khi cả hai khớp. Lỗi kỹ thuật, hủy hoặc thiếu snapshot chặn kết luận. CLI trả mã 0 nếu tạo báo cáo thành công, kể cả khi có sai lệch. Đọc `counts` và từng ca. `delta` tính ứng viên trừ nền.

## Bằng chứng cục bộ

- Đỏ trên nền với `python -m pytest -q tests/test_stream_vertex_benchmark.py -x`, thiếu module mới. Kiểm so sánh riêng đỏ khi thiếu `compare`. Xanh sau khi có cả hai. Chạy bộ mở rộng theo thân PR.
- Dry-run cố ý cài hai lỗi. Ca lời mời thừa từ “con” ở đầu ra giả, phần hiển thị giữ nguyên. Ca cảm ơn khớp Writer nhưng giao diện giả đổi người nói. Kết quả 0 đạt, 2 trượt, 0 chặn, 0 bỏ sót. Đây là ca mô phỏng lỗi thêm từ, không phải bản ghi từ staging.
- Ba lần gửi giả gồm một lần thử lại, 3/3 có trace và giá. 60 token vào, 6 ra, tổng 600 ms và 0,000006 USD giả lập. So với chính fixture, mọi chênh lệch bằng 0. Test riêng hủy với giá và token ra bị thiếu cho tổng tương ứng chưa đo. Chưa xác minh chi phí hoặc chất lượng Vertex thật.
