# Chuẩn bị nghiệm thu lại #353 · 30/12/2026

**Đã kiểm ngoại tuyến. Chưa chạy staging.** [PR #917](https://github.com/thomasMinh1995/firstframe-ai/pull/917) tại `31d7c038`, nền dev `e9fdc33c` sau Import #916. Chờ quyết định merge. Giữ [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353), [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) và [#801](https://github.com/thomasMinh1995/firstframe-ai/issues/801) mở.

## Kết quả ngoại tuyến

So sánh riêng Story Plan và dàn cảnh giữa dev sau #916 và bản PR. Mỗi phản hồi dùng lại đều khớp mã kiểm của bước, chỉ dẫn, đầu vào và schema. Dừng khi dàn cảnh giữ được bản đầu, không phát lại Writer trên nguồn đã đổi. Dùng ca phát triển 01 của [lô đã dừng](staging-4abdf1d2.md) và provider giả đọc phản hồi đã lưu. Không thay đổi bản ghi gốc, không dùng hai ca giữ kín để điều chỉnh. Không gọi Gemini, không bật billing.

| Điểm kiểm | Trước sửa | Sau sửa |
|---|---|---|
| Dàn cảnh | Hệ thống dùng 4 phản hồi vì yêu cầu viết lại thao tác chung | Dùng 2 phản hồi, giữ phương án đầu khi đề bài, hai người, thứ tự gỡ và kéo trong hành động đều khớp |
| Góp ý Story Plan | Chặn nhận xét vì trích từ ràng buộc như lời thoại, mã `invalid_quote` | Một câu hỏi cần làm rõ, trạng thái `uncertain`, không xuất bản nhận định sai hay yêu cầu thêm lời thoại |

Chênh lệch trên chỉ đo lần phát lại. Không suy ra mức tiết kiệm quota thực tế, độ ổn định của Gemini hoặc chất lượng kịch bản sẽ sinh tiếp. Bản sửa không xử lý lỗi HTTP 503.

- 16 ca hồi quy đạt, gồm giữ ràng buộc riêng một người, thứ tự, nguồn trích và góp ý đã có căn cứ.
- Bộ QA cục bộ kiểm 6/6 brief cùng checksum, 16 prompt khớp, 6 kiểm thử chính sách đạt. Kiểm hồ sơ nguồn nhận 6/6 hợp lệ và loại 55/55 biến thể sai. Không tạo quyền chạy, không tái sử dụng dự án cũ.
- Cấu hình workflow chỉ đổi `author_scene_policy` từ 31 lên 32. Checkpoint cũ đọc được. Hệ thống chặn tiếp tục khi cấu hình khác trước khi gọi provider. Không đổi retry, chờ, hạn mức hoặc nhà cung cấp.

## Trước khi chạy thật

1. Sau khi được phép merge, xác minh SHA squash và triển khai, cả hai image, health, cấu hình workflow, trace và bộ prompt. Khóa lại bộ QA ngoại tuyến theo đúng SHA đó.
2. Kiểm tra Gemini bằng nguồn quan sát được phép. Xác minh Developer API miễn phí, billing tắt và còn ít nhất 96 lượt miễn phí tại thời điểm chạy. Giữ gemini-3.5-flash-lite, timeout 180 giây mỗi yêu cầu. Chưa có kết luận về độ ổn định ở lần rà này.
3. Báo người phụ trách trước khi chạy staging. Giữ bộ sáu ca tách biệt, không ghép điểm lô cũ. Mức trần 16 lượt mỗi ca, 96 lượt mỗi lô, tính cả retry. Dừng nếu 503 hoặc 429 cùng mã lặp lần hai trong lô, thiếu bằng chứng hoặc điều kiện môi trường thay đổi. Không tự chạy bù.
4. Đối chiếu nội dung từ brief đến PDF, đặc biệt người thực hiện, thứ tự hành động, cách xưng hô và điểm dừng. Ghi riêng kết quả góp ý và tình trạng dịch vụ.

Theo [plan #353](plan.md), yêu cầu 6/6 phim liền mạch, 58/58 mốc và 13/13 điểm cắt đúng. Cả sáu PDF phải khớp phiên bản và khối Writer. Mỗi phim dài 120–180 giây, không lặp thoại. Đối soát 100% lượt gửi.

## Kiểm tra bản sửa

- 1.999 kiểm thử backend liên quan, 62 suite frontend, typecheck, lint, build, 62/62 kiểm thử mobile tại 320 và 390 px đều đạt trên máy. Mobile chỉ đổi cổng localhost của fixture do cổng chuẩn đang bận.
- Đã kiểm chênh lệch PR, 9 tệp, +207 và −4 dòng. Phần sửa không đổi sau khi đồng bộ #916.
- 4/4 job CI đạt trên `31d7c038`, gồm [backend, frontend, browser](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52703966113) và [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52703966072). Đã tự review. PR còn mở, chưa có review độc lập tại thời điểm kiểm.
