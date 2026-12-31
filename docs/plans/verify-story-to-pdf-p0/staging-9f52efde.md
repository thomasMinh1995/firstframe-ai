# Nghiệm thu lại #353 · 29/12/2026 · 9f52efde

**Chưa đạt điều kiện nghiệm thu.** Dừng ở ca 01 do Gemini trả HTTP 503 lần thứ hai. Ca 01 có Story Plan nhưng chưa có dàn cảnh, Writer hoặc PDF. Ca 02–06 chưa chạy. Giữ mở [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353), [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725) và [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356). Chưa chuyển sang Screenplay Version Comparison.

[Chuẩn bị sau #888 và #889](retest-after-725-356.md) · [Bản triển khai](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52485078920) · [Phiếu v1](../../evaluations/screenplay-quality-rubric-v1/README.md) · [Phiếu v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md)

## Điều kiện và phạm vi

- Lô 4+2 trên `9f52efded4613f81dd5b635f2d2c4ea429ce94e4`, mỗi brief một dự án mới. Giờ Việt Nam. Kiểm trước và sau xác nhận backend healthy, cùng nhãn, SHA runtime, image ID bắt đầu bằng `sha256:c10d7932e556` và cùng dấu băm nguồn. Không chèn bản vá vào image.
- Chạy thử 6/6 đầu vào ngoại tuyến. Xác nhận lại chính sách cảnh 31, 16 tệp prompt, Gemini Developer `gemini-3.5-flash-lite`, Langfuse đúng dự án, container QA cách ly, SQLite tạm. Trần 180 giây/yêu cầu, 16 lượt/ca gồm thử lại, 96 lượt/lô. Không thấy tác vụ QA dùng chung đã biết trên máy lúc kiểm.
- Billing tắt trước và sau. Trước lô dùng 48/500 lượt ngày. Lúc 16:08:43 bộ đếm mới ghi 50. Đọc lại lúc 16:10:17 ghi 53/500, còn 447 lượt. Tổng lượt gửi được xác nhận độc lập bằng log và trace. Chưa có chứng từ chi phí tiền tệ riêng.

## Diễn biến ca 01

| Giờ nhận phản hồi | Bước | HTTP | Giây chờ |
|---|---|---:|---:|
| 16:06:35 | Phân tích | 200 | 1,388 |
| 16:06:39 | Lập Story Plan | 503 | 1,395 |
| 16:07:52 | Nối lại bước lập Story Plan sau khi chờ 65 giây | 200 | 7,006 |
| 16:08:01 | Critic Story Plan | 200 | 8,700 |
| 16:08:02 | Tạo dàn cảnh | 503 | 1,490 |

Hai lần lập kế hoạch có cùng dấu băm đầu vào và prompt. Đã dùng hết một lần nối an toàn của ca. Dừng ở trạng thái `partial / outline / unavailable` lúc 16:08:03. Không gửi thêm, không chạy bù. Lỗi dịch vụ xuất hiện trước khi có dàn cảnh để kiểm #725. Không có HTTP 429. Chưa xác định nguyên nhân gốc của 503.

Tổng 19,979 giây chờ provider, trung vị 7,006 giây trên ba phản hồi thành công, chưa tính chờ nối, SSH và đối soát. Ba phản hồi có số liệu ghi 13.046 token vào và 1.960 token ra, tổng 15.006. Hai lỗi 503 không có số liệu token.

## Bằng chứng và kết quả chấm

- **Đối soát** · 5/5 lượt gửi khớp Langfuse, gồm cả hai lỗi. Không thấy lượt sinh ngoài log. Bộ kiểm cục bộ thêm cho lô này ban đầu chỉ tìm trong trace sinh, báo thiếu brief và dừng ở bước đối soát sau ca 01. Brief gốc có trace riêng khớp mã trace, SHA, trạng thái và dấu băm. Hai mốc còn lại khớp trace sinh. Tổng 3/3. Đã sửa bộ kiểm QA cục bộ, kiểm lại một mẫu đúng và ba mẫu sai. Điều kiện dừng do 503 lặp vẫn áp dụng. Đã giữ log gốc, lưu 62 tệp bằng chứng riêng ngoài Git và dọn bản truyền tạm sau khi khớp checksum.
- **#353** · Codex chấm riêng Story Plan ca 01. V1 đạt 9/9 mốc gồm 2/2 điểm dừng. V1.1 đạt cùng 9 mốc và 2/2 kiểm tra phạm vi. Phần mở ghi hai lần kéo, khóa mắc và dừng tay. Phần giữa giữ thứ tự gỡ vải, chà nến, cùng kéo. Phần kết dừng ở câu hỏi của cha. Chưa xác minh dàn cảnh, Writer và PDF. Cả lô có 0/6 PDF, chưa chấm được liền mạch cuối, 58 mốc, 13 điểm cắt, A/B, thoại lặp hay thời lượng. Chưa có dữ liệu để so chất lượng đầu cuối với [lô trước](staging-af183b6b.md).
- **#356** · 6/6 kiểm tra tham chiếu tới thẻ hợp lệ, một nhận xét công bố khớp thẻ và phiên bản bản thảo. Không thấy mã nội bộ trong thông báo. Đối chiếu qua nội dung bản áp dụng, phiên bản ứng viên và ID nhận xét. Bước plan không cung cấp ID artifact riêng để kiểm chéo trực tiếp. Nhãn về câu kết chuyển từ `mismatch` ở lô cũ sang `uncertain`. Góp ý vẫn yêu cầu xác nhận lại vị trí va-li và việc Mai chưa trả lời trong cùng thẻ cuối. Kế hoạch đã đặt va-li trong ngưỡng cửa, không có hành động đưa ra ngoài và kết ngay ở câu hỏi. Theo toàn bản, điểm này phù hợp. Đề nghị viết thêm trong phản hồi thô không xuất hiện trong ghi chú đã lưu, nhưng nhận xét thiếu căn cứ vẫn hiển thị. Một ca chưa đủ kết luận mức cải thiện chung.
- **#725** · Chưa kiểm chứng được sửa đổi trên đầu ra mới. Không có căn cứ quy lỗi dừng cho bộ kiểm hành động.

## Bước tiếp theo

Kiểm tra độ ổn định của dịch vụ và rà ngoại tuyến cách Critic đánh giá điểm cắt theo toàn bản, kể cả nhãn `uncertain`. Giữ riêng lô đã dừng. Khi có quyết định chạy mới, khóa lại SHA, kiểm môi trường và hạn mức rồi bắt đầu đủ 4+2. Không ghép các lô hoặc chọn lại đáp án.
