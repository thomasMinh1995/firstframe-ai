# Phase 1 · Hiệu chỉnh #405 sau #353 và #356

- Dev `25be50851d7a2b74676952184f76082a6c2c4948` ngày 15/12/2026. [#385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) lưu sáu lượt staging và phạm vi BK-07. Dùng bản lưu của đợt này, độc lập với việc merge báo cáo.
- Bước 03 trước 04, một [PR](pr-2-body.md) `feat/score-family-films-with-rubric-v1-1` → dev, dự toán 475 dòng. Kiểm từng nguồn trước khi lập phiếu. Giữ A/B riêng, khóa định danh và chấm lại từng mốc thay đổi. Giữ v1, mọi điểm cắt và điều cấm. Kiểm thời lượng từng cảnh, lựa chọn và hệ quả.
- Từ backend chạy `python -m pytest -q tests/test_metric_v1_1.py`, dự kiến đỏ do chưa có bộ chấm. Khi xanh, thử thiếu/sai nguồn, thứ tự, mốc, cảnh im lặng và khoảng giao. Tái lập từng bản gốc. Kiểm backend, frontend, mobile, diff dưới 500 dòng và CI đúng SHA.
- Kết quả cục bộ ở [phiếu v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) và [mô tả PR](pr-2-body.md). 19 ca đỏ trên dev vì thiếu metric_v1_1 rồi 19 ca xanh. Đã khóa bảng nguồn và sáu phiếu riêng, so 290 dòng. Chỉ đổi nhãn thao tác khâu. Không triển khai ứng dụng hay thay đổi billing.

## Lộ trình sáu giai đoạn cho phim gia đình Việt Nam

Bản kế hoạch ngày 14/12/2026 chia công việc thành 28 bước. Bảng giữ thứ tự, mức ưu tiên và tiêu chí đối chiếu. Trạng thái thực hiện của #405 ở phần trên. Các thay đổi về thời lượng, lựa chọn nhân vật và điểm cắt đã vào dev qua #451–#454. Việc đánh giá chất lượng trên phim hoàn chỉnh cần bằng chứng riêng.

Dùng [sáu ca gốc](../../../demo/evaluations/family-short-film-golden-v1/README.md) dài 2–3 phút cho hồi quy. Tách bốn ca phát triển 5–7 phút khỏi hai ca kiểm cuối. Ghi lượt đầu, lần thử lại, bản chọn, checksum PDF, model, độ trễ và chi phí theo từng ca. So từng yếu tố riêng để phân biệt tác động của cách chấm, thời lượng và model.

### Giai đoạn 1 · Chuẩn hóa dữ liệu và metric · 01–04

| Bước | Mục tiêu | Issue | Ưu tiên | Kiểm chứng |
|---|---|---|---|---|
| 01 | Đo sáu ca gốc và chỉ ra bước lệch đầu tiên trên staging | [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) | P0 | Ghi bước lệch đầu tiên, kể cả lượt dừng trước PDF. |
| 02 | Chốt phạm vi Critic theo hai lượt BK-07 | [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) | P0 | Phân biệt nhận xét đúng bằng chứng với nhận xét sai đích. |
| 03 | Phân loại yêu cầu tác giả và rà đáp án của sáu ca | [#405](https://github.com/thomasMinh1995/firstframe-ai/issues/405) | P0 | Phân loại mốc bắt buộc, tự do sáng tạo và điều cấm của từng ca. |
| 04 | Hiệu chỉnh và khóa metric v1.1, bảo toàn v1 | [#405](https://github.com/thomasMinh1995/firstframe-ai/issues/405) | P0 | Chấm lại cùng đầu ra theo hai phiên bản để tách ảnh hưởng của metric. |

### Giai đoạn 2 · Phát triển câu chuyện · 05–10

| Bước | Mục tiêu | Issue | Ưu tiên | Kiểm chứng |
|---|---|---|---|---|
| 05 | Truyền thời lượng 120–420 giây từ brief đến PDF | [#406](https://github.com/thomasMinh1995/firstframe-ai/issues/406) | P0 | So thời lượng ở nguồn, bản chọn và PDF. |
| 06 | Phát triển Story Plan có lựa chọn, hệ quả và chuyển biến quan hệ | [#407](https://github.com/thomasMinh1995/firstframe-ai/issues/407) | P0 | Đọc chuyển biến trước điểm cắt, giữ đúng lựa chọn của tác giả. |
| 07 | Phân bổ thời lượng theo diễn biến từng cảnh | [#408](https://github.com/thomasMinh1995/firstframe-ai/issues/408) | P0 | Đối chiếu thời lượng với lời nói, hành động và khoảng lặng. |
| 08 | Kiểm đúng cảnh, thứ tự, trạng thái nối và điểm dừng trước Writer | [#408](https://github.com/thomasMinh1995/firstframe-ai/issues/408) | P0 | Kiểm vai, thứ tự, trạng thái đạo cụ và câu cuối trên cả hai luồng. |
| 09 | Giữ đối đáp tự nhiên và khoảng lặng đúng vai | [#357](https://github.com/thomasMinh1995/firstframe-ai/issues/357) | P0 | Kiểm câu đáp khi hành động vẫn đang diễn ra. |
| 10 | Đọc diễn thử, bỏ nhịp lặp và bảo toàn câu kết | [#357](https://github.com/thomasMinh1995/firstframe-ai/issues/357) | P0 | Đọc thành tiếng và đánh dấu hành động lặp hoặc câu sau điểm dừng. |

### Giai đoạn 3 · Đối chứng thời lượng · 11–15

| Bước | Mục tiêu | Issue | Ưu tiên | Kiểm chứng |
|---|---|---|---|---|
| 11 | Chuẩn bị bốn brief phát triển 5–7 phút | [#409](https://github.com/thomasMinh1995/firstframe-ai/issues/409) | P0 | Dùng hai ca mở rộng và hai ca mới, mỗi ca có ID và checksum. |
| 12 | Niêm phong hai brief kiểm cuối độc lập | [#367](https://github.com/thomasMinh1995/firstframe-ai/issues/367) | P1 | Giữ riêng đáp án, chỉ chia sẻ mã ẩn danh và checksum. |
| 13 | Chạy hồi quy sáu ca 2–3 phút theo v1 sau khi sửa | [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) | P0 | Đối chiếu 6 PDF với bản chọn, điểm dừng A/B và chủ thể qua từng bước. |
| 14 | So sánh hai nhóm thời lượng theo v1.1 và trace Langfuse | [#409](https://github.com/thomasMinh1995/firstframe-ai/issues/409) | P0 | Giữ cùng nội dung và cấu hình, đối chiếu các checkpoint trên cùng trace. |
| 15 | Kết luận có nên chọn mặc định 5–7 phút | [#409](https://github.com/thomasMinh1995/firstframe-ai/issues/409) | P0 | Giữ mặc định hiện có nếu thiếu lượt, có hồi quy hoặc kết quả trái chiều. |

### Giai đoạn 4 · Chọn model và nghiệm thu độc lập · 16–18

| Bước | Mục tiêu | Issue | Ưu tiên | Kiểm chứng |
|---|---|---|---|---|
| 16 | Chọn provider và model riêng cho từng công đoạn | [#354](https://github.com/thomasMinh1995/firstframe-ai/issues/354) | P1 | Ghi model và cấu hình riêng của từng bước. |
| 17 | So Gemini Flash với Flash-Lite theo từng bước và nhóm thời lượng | [#355](https://github.com/thomasMinh1995/firstframe-ai/issues/355) | P1 | Thay một model mỗi lượt, giữ cố định đầu vào và rubric. |
| 18 | Khóa cấu hình ứng viên và mở hai ca kiểm cuối một lần | [#367](https://github.com/thomasMinh1995/firstframe-ai/issues/367) | P1 | Chỉ mở bộ kiểm độc lập một lần sau khi khóa ứng viên. |

### Giai đoạn 5 · Ảnh, PDF và giao diện · 19–22

| Bước | Mục tiêu | Issue | Ưu tiên | Kiểm chứng |
|---|---|---|---|---|
| 19 | Tích hợp dịch vụ tạo ảnh cho staging | [#358](https://github.com/thomasMinh1995/firstframe-ai/issues/358) | P1 | Kiểm ảnh gắn với đúng cảnh và nguồn đã lưu. |
| 20 | Kiểm người, đạo cụ và bối cảnh qua nhiều cảnh | [#359](https://github.com/thomasMinh1995/firstframe-ai/issues/359) | P1 | Đối chiếu ảnh liên cảnh theo hành động và trạng thái đạo cụ. |
| 21 | Nghiệm thu PDF minh họa nhiều trang đúng bản chọn | [#360](https://github.com/thomasMinh1995/firstframe-ai/issues/360) | P1 | Kiểm số trang, đúng ảnh và phương án tải bản chỉ có chữ. |
| 22 | Kiểm toàn luồng trên desktop và mobile | [#361](https://github.com/thomasMinh1995/firstframe-ai/issues/361) | P1 | Kiểm đường đi từ brief đến PDF, cả bàn phím và màn hình hẹp. |

### Giai đoạn 6 · Hạ tầng và model mở · 23–28

| Bước | Mục tiêu | Issue | Ưu tiên | Kiểm chứng |
|---|---|---|---|---|
| 23 | Tính VRAM, tải và chi phí theo hai nhóm thời lượng | [#362](https://github.com/thomasMinh1995/firstframe-ai/issues/362) | P2 | Đo tải theo phân bố thật của từng công đoạn. |
| 24 | Triển khai máy chủ vLLM riêng nếu phương án khả thi | [#363](https://github.com/thomasMinh1995/firstframe-ai/issues/363) | P2 | Chỉ thử khi dự toán tài nguyên và chi phí khả thi. |
| 25 | Tích hợp vLLM vào StructuredProvider | [#364](https://github.com/thomasMinh1995/firstframe-ai/issues/364) | P2 | Giữ hợp đồng dữ liệu có cấu trúc và cách báo lỗi. |
| 26 | Đối chứng vLLM với Gemini trên cả hai nhóm | [#365](https://github.com/thomasMinh1995/firstframe-ai/issues/365) | P2 | So chất lượng và chi phí trên cùng đầu vào đã khóa. |
| 27 | Đánh giá phối hợp model theo công đoạn | [#366](https://github.com/thomasMinh1995/firstframe-ai/issues/366) | P2 | Đo từng bước trước khi ghép các model. |
| 28 | Quyết định có nên fine-tune từ bằng chứng còn lại | [#368](https://github.com/thomasMinh1995/firstframe-ai/issues/368) | P2 | Chỉ xem xét sau khi phân loại lỗi còn lại và quyền sử dụng dữ liệu. |
