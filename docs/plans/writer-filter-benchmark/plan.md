# Benchmark Writer A–D · #655

Nền [dev d989e91](https://github.com/thomasMinh1995/firstframe-ai/commit/d989e91b2688b67eb80f4e8782ec35f5f966e514). Một PR QA `feat/benchmark-gemini-writer-filters` → `dev`. Dự toán +472/−0 dòng gồm script, kiểm thử, kế hoạch và [mẫu PR](pr-1-body.md). Bổ trợ #355 và #297, giữ nguyên ứng dụng.

## Phép đo

1. Khóa manifest v1, hai tệp đầu vào và 13 cảnh. Cùng bản nguồn, trạng thái trước cảnh, ngôn ngữ, prompt, schema và timeout. Chỉ nạp trường phục vụ Writer. Đối chiếu riêng nguồn của từng dàn cảnh. Kiểm mã băm trước mỗi lần gửi.
2. Kiểm billing tắt ở dự án Gemini và đúng Developer API. Không dùng đường Vertex của dịch vụ đang chạy. Xác minh hai model và cho phép dùng dữ liệu QA. Chạy cách ly, không ghi vào DB ứng dụng. Không lưu khóa hoặc nội dung QA vào Git hay Langfuse.
3. Pilot hai phim hồi quy, xem bằng chứng và khóa cấu hình rồi chạy bốn phim còn lại. Tái sử dụng pilot nếu không đổi cấu hình. Một lần sinh thành công cho mỗi cặp cảnh và model. Giữ lỗi trong mẫu số, tách lần gửi lại do từ chối 429/503 khỏi phát lại. Không tự gửi nếu trạng thái không rõ.
4. Ghép bản đọc trước lọc bằng diễn biến và lời đã chốt, câu dẫn và thoại đúng vị trí. Phát lại cùng kết quả với bộ hiện tại và bộ thử. A/C dùng Flash-Lite 3.5, B/D dùng Flash 3.8. Chỉ nới phản ứng có giới hạn và lời bổ sung hợp vai trong lượt được phép. Giữ kiểm thứ tự, chủ thể, thoại khóa, im lặng, trạng thái và mốc cắt. Chạy riêng từng tiến trình QA.
5. Khóa phiếu ẩn nhãn trước khi so kết quả. Chấm theo [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md), đối chiếu từng câu, nguồn và vị trí. Báo số mốc đạt, trượt, chưa rõ, bốn trục kể chuyện và ước lượng giây sau lọc. Đánh dấu sai lệch đã có từ dàn cảnh. Chỉ quy lỗi cho bộ lọc khi có đối chứng cùng phản hồi.
6. Đọc lại trace theo SHA, mã cảnh, hash request và phản hồi. Phân biệt bản đọc chẩn đoán, kết quả replay và lượt thật từ brief đến PDF. Trước khi đổi cấu hình sản phẩm cần xác nhận lại toàn luồng trên staging.

## Kiểm

- Chạy `python -m pytest -q tests/test_writer_filter_benchmark.py` từ backend trước và sau thêm công cụ. Kiểm nhãn nguồn câu kết, giữ thứ tự, nới có giới hạn, cách ly và từ chối sai hash.
- Chạy lại kiểm thử Writer, toàn backend, frontend theo lockfile, kiểm mobile, diff và CI. Trước PR kiểm giới hạn dưới 500 dòng. Hoàn tác bằng cách gỡ script QA và test.

## Phát lại và kiểm chứng

- Dùng interpreter riêng với cấu hình QA ngoại tuyến. Từ backend, chạy `python -m scripts.writer_filter_benchmark project.json receipt.json --trace observations.json`. Chỉ ghi stdout vào thư mục QA riêng. Mỗi lần chỉ đọc một cảnh.
- `project.json` là ProjectResponse trước khi viết. `receipt.json` lưu n (đếm từ 1), model, sha, environment, tid, raw, parsed, stored (các khối kind/text/speaker) hoặc lỗi Writer. Băm byte tệp thành project_sha256. Lấy scene, input, prompt, schema, raw, parsed theo `workflow_tracing.fingerprints` của ứng dụng.
- `observations.json` có tid và danh sách rows. Mỗi hàng mang tid, release, env, name, model và meta của observation. Lọc đúng scene_sha256. Bắt buộc đủ screenplay_generation và writer, kiểm value_sha256 khi thành công. Trường hợp API không trả nội dung, chỉ ghi nhận trạng thái và trace, không dựng kịch bản.
- Đối chiếu theo câu hành động và nguyên lượt thoại. Dành phần bắt buộc cho dàn cảnh và câu khóa trước khi đếm chi tiết Gemini. exact là nguyên văn trong khoảng giữa các mốc, moved là nguyên văn ở khoảng khác. absent có thể do viết lại hoặc loại bỏ. Đọc lại phần unattributed để nhận ra câu đã đổi chữ.
- C/D là thử nghiệm có giới hạn trong QA, chỉ thêm một số cử chỉ đúng người và một câu ngắn trong lượt được phép. Không dùng để tự duyệt. Không thay đổi đầu vào, model hay gọi thêm API khi phát lại. Chấm lại mọi mốc ở cả hai nhánh.
- Trước khi công bố, tách độ phủ API, điểm trên mốc có căn cứ và tỷ lệ qua đủ phim. Không ghép hai model thành một phim. Không tính trùng nhánh có cùng văn bản. Báo riêng thời lượng ước lượng và cảnh bị thiếu. Phiếu do công cụ đọc, chưa phải hai độc giả độc lập.

## Tình trạng triển khai

- [Issue #655](https://github.com/thomasMinh1995/firstframe-ai/issues/655) · PR nháp vào dev. Xem trạng thái CI theo SHA trên [nhánh](https://github.com/thomasMinh1995/firstframe-ai/pulls?q=is%3Apr+head%3Afeat%2Fbenchmark-gemini-writer-filters). Không tự merge.
- Đỏ trên d989e91 do chưa có scripts.writer_filter_benchmark. Khi tự rà có thêm lỗi gán nhầm câu lặp và so sánh JSON thiếu giá trị mặc định. Đã sửa, kiểm 12 test riêng và đối chiếu lại bản hiện hành từ cùng biên nhận.
- Đã chạy pilot trước khi mở rộng. Tách lỗi 503 và timeout 180 giây khỏi điểm nội dung. Không đưa raw, trace, khóa hay đáp án ca kín vào Git. Thay đổi điều kiện QA trong lúc tự rà chỉ được áp dụng khi chạy lại toàn bộ biên nhận với cùng phiên bản cuối.
