# Nghiệm thu #353 ngày 30/12/2026 · 4abdf1d2

**Chưa đạt nghiệm thu cả lô.** Dừng sau ca 01 vì Gemini trả HTTP 503 lần thứ hai. Ca 01 có bản phim và PDF đúng phiên bản. Ca 02–06 chưa chạy. Giữ [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) mở. Không chạy bù hay ghép điểm với lô cũ. Tất cả thời gian dưới đây theo giờ Việt Nam.

## Điều kiện và tổng kết

Đã xác minh [bản triển khai #914](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52696385456) trên [dev 4abdf1d2](https://github.com/thomasMinh1995/firstframe-ai/commit/4abdf1d2631b772646149a755520cb1238920a6b). Frontend và backend khớp SHA. Backend healthy, image ID bắt đầu bằng `sha256:d30d93ce`. Trước lô, ngay lúc bắt đầu và sau lô lúc 14:06:02, backend vẫn cùng image. [#915](https://github.com/thomasMinh1995/firstframe-ai/pull/915) được merge sau mốc này. Nếu kiểm lần nữa cần xác minh lại bản đang chạy.

Bộ sáu brief khớp checksum, trong đó có hai ca A/B giữ riêng. Dùng container QA tạm từ image staging, không chèn bản vá, SQLite mới, đúng dự án Langfuse. Không góp ý hoặc sửa tay. Gemini Developer `gemini-3.5-flash-lite`, 16 prompt khớp, timeout 180 giây, tối đa 16 lượt/ca và 96 lượt/lô kể cả retry. [Thăm dò trước lô](readiness-4abdf1d2.md) được tính riêng.

| Tiêu chí | Đã xác minh đạt | Trượt trong phần đã chấm | Chưa xác minh |
|---|---:|---:|---:|
| PDF mở được và khớp bản chọn | 1 | 0 | 5 |
| Liền mạch v1 đến PDF | 1 | 0 | 5 |
| Mốc bắt buộc v1 tại PDF | 9 | 0 | 49 |
| Điểm dừng tại PDF | 2 | 0 | 11 |
| Mốc A/B ở từng tầng dàn cảnh áp dụng, Writer và PDF | 0 | 0 | 5 |
| Ước tính 120–180 giây | 1 | 0 | 5 |
| Đọc diễn trọn phim có bấm giờ | 0 | 0 | 6 |

Ca 01 đạt phần kỹ thuật PDF và liền mạch. Góp ý còn thiếu. Các ô chưa xác minh không được tính là đạt hoặc trượt. Không có kết luận về tính độc lập của A/B từ lô này.

## Hai lỗi và quyết định dừng

| Lượt | Bước | HTTP | Kết quả |
|---|---|---:|---|
| 1–3 | Phân tích, lập kế hoạch, góp ý kế hoạch | 200 | Lưu kế hoạch. Chặn góp ý vì dẫn chứng sai. |
| 4–7 | Hai lượt tạo và kiểm tra dàn cảnh | 200 | Bản đầu bị chặn, bản thứ hai qua kiểm tra. |
| 8 | Writer cảnh 1, 14:02:58 | 503 | Giữ checkpoint ở bước viết. Chờ 65 giây. |
| 9–10 | Nối Writer, sau đó viết cảnh 2 | 200 | Đúng cảnh, cùng input, prompt và schema ở lượt 8–9. Không lập lại kế hoạch. |
| 11 | Góp ý cảnh 1 | 200 | Trạng thái ready, không có ghi chú. |
| 12 | Góp ý cảnh 2, 14:04:21 | 503 | Góp ý chưa đủ. Giữ PDF, dừng cả lô trước ca 02. |

- Một lần resume đã xác minh. Lỗi đầu ở lần viết thường, không phải lúc tự sửa. Nhánh chặn lượt sửa đã dùng hết của #891 chỉ có bằng chứng ngoại tuyến. Khi kết thúc, trạng thái `ready/done`, đủ 2/2 cảnh, `review_error_code=incomplete`, không thể tiếp tục. Lỗi lặp ưu tiên dừng kể cả ở góp ý tùy chọn. Đã đóng quyền gửi của lô.
- Langfuse khớp 12/12 lượt, gồm cả hai 503. Không phát hiện lượt sinh ngoài log. 14/14 đối chiếu nguồn khớp, gồm một brief ở trace riêng và 13 mốc trên trace sinh. Cả sáu tầng dữ liệu đều liên kết được. Tổng thời gian chờ provider 30,777 giây, trung vị 2,231 giây trên 10 lượt thành công, không gồm chờ retry hoặc đối soát.
- Billing tắt trước và sau, dùng mức miễn phí. Quota tăng từ 55 lên 67/500 lượt đã dùng, còn 433. 10 phản hồi có số liệu gồm 27.685 token vào và 3.484 token ra, tổng 31.169. Hai 503 không có số liệu token. Không suy ra token của các lượt lỗi.

## Ca 01 · Chiếc khóa kéo

Codex chấm trên cùng snapshot theo [v1](../../evaluations/screenplay-quality-rubric-v1/README.md) và [v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md). Story Plan, đề xuất dàn cảnh cuối, dàn cảnh áp dụng, Writer và PDF đều đạt 9/9 mốc v1, gồm 2/2 điểm dừng. V1.1 giữ nguyên kết quả và đạt thêm 2/2 kiểm tra phạm vi ở mỗi tầng.

- Cảnh 1, khối 4–8. Hai lần kéo không thành, vải vẫn mắc và Mai dừng tay trước khi ba can thiệp. Cảnh 2, khối 1, 3 và 5. Ông Phúc ngồi xuống, gỡ mép vải rồi chà nến.
- Cảnh 2, khối 6–9. Mai giữ vải, ông Phúc kéo và khóa trượt qua chỗ mắc. Chấm đạt vì có phân công thao tác theo [mẫu hiệu chỉnh](../../evaluations/screenplay-quality-rubric-v1/calibration-key.md). Khối 10 kết đúng câu hỏi của ba, không có lời đáp hoặc hành động sau mốc.
- Mở, chuyển biến quan hệ và kết rõ. Thoại còn giải thích việc đã thấy ở khối 3–4 cảnh 2. Mai không gọi trực tiếp “ba” trong câu thoại duy nhất của mình. Không thấy dùng sai vai xưng hô. Đây là chi tiết cần đọc lại nếu yêu cầu bắt buộc phải có lời gọi trực tiếp.
- PDF A4 hai trang đã mở và kiểm tra hình ảnh, khớp 18/18 khối theo thứ tự, cả tiêu đề, người nói và ba câu thoại. Không lặp thoại. Thời lượng ước tính 60 + 78 = 138 giây dựa trên `performed_seconds` và 190 tiếng thoại/phút. Có nhiều cử chỉ đệm. Nếu giảm một giây ở mỗi trong 20 cử chỉ đệm khớp, ước tính còn 118 giây. Chưa có số đo đọc diễn.

## Hai điểm cần kiểm tra ngoại tuyến

1. **Kiểm dàn cảnh.** Bộ góp ý chặn bản đầu vì cho rằng chỉ ba được kéo. Brief cho phép hai cha con cùng kéo thử. Đây là dấu hiệu chặn nhầm ở bước đánh giá nghĩa. Bản sau vẫn giữ phối hợp nhưng tốn thêm một lượt tạo và một lượt kiểm tra. Chưa đủ căn cứ quy lỗi cho bộ kiểm thứ tự hành động.
2. **Góp ý Story Plan.** API trả 200, sáu tham chiếu quyết định có ID hợp lệ. Góp ý trích cách xưng hô trong ràng buộc như thể có trong đoạn dẫn. Phát lại phản hồi đã lưu qua bộ kiểm xuất bản tái hiện `invalid_quote`. Hệ thống đã chặn nhận xét này, không hiển thị cho người viết. Cần phân biệt với lỗi 503 khi góp ý cảnh 2.

Ưu tiên dùng lại các phản hồi đã lưu để kiểm hai tình huống trên trước khi cân nhắc lô mới. Bằng chứng chi tiết và phiếu điểm lưu riêng ngoài Git. Bản chuyển tạm trên VM đã được dọn sau khi đối chiếu checksum.
