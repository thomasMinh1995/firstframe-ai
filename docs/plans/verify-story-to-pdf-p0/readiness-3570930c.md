# Chuẩn bị nghiệm thu #353 sau #890 · 29/12/2026

**Chưa chạy lô mới.** Chỉ dùng Cloud Monitoring và nhật ký có sẵn để đánh giá Gemini. Không gửi yêu cầu thăm dò, không dùng lại phiên dở dang và không bật billing. Các mốc giờ dưới đây theo giờ Việt Nam.

## Phiên bản và bộ kiểm thử

- [PR #890](https://github.com/thomasMinh1995/firstframe-ai/pull/890) đạt 4/4 kiểm tra trước merge. Đã đối chiếu diff, SHA, trạng thái review và issue. Squash từ `1a2bf755` lúc 16:29:44 thành [`3570930c`](https://github.com/thomasMinh1995/firstframe-ai/commit/3570930ca2372bf286c8740aa8724f9ede331c30). Nội dung trùng bản đã kiểm. Local và origin cùng chuyển `dev` từ `9f52efde` đến `3570930c`, `main` giữ `180612ad`.
- [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52491497303), [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52491496876) và [triển khai tự động](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52491496939) đều thành công trên SHA squash. Log hoàn tất lúc 16:40:17 ghi `deploy=success` và `probe=200/200/401` cho health, trang chủ và truy vấn danh tính chưa đăng nhập. Chưa chạy container nghiệm thu hoặc kiểm tra trực tiếp runtime sau triển khai.
- Checkout tách biệt trên SHA squash có 233/233 bài kiểm tra liên quan đạt. Phát lại ngoại tuyến nhận xét thiếu căn cứ của ca 01 qua lớp Critic bị chặn tại `invalid_decision`, dữ liệu nguồn giữ nguyên. BK-07 đạt 7/7 ở hai lượt, nhóm mở rộng giữ 4/4 nội dung và 3/4 nhãn. Chưa biết tỷ lệ tạo được góp ý hợp lệ trên đầu ra mới.
- Sáu brief khớp checksum, đọc lại đúng qua SQLite tạm. Bộ QA riêng đã kiểm 4 ca chính và 2 ca kín bằng chế độ ngoại tuyến, không phát sinh lượt gửi. Cấu hình chỉ đổi dấu băm `gemini_plan_review` so với lô trước. Giữ chính sách cảnh 31 và 16 tệp prompt. Dấu băm ứng dụng `e6ceb973797c838a15d9eab479486f7add3bfabbc9ee84b1ca5019bb40b347d1`, workflow `a931083184ba5a50e450612e2a2ccdef5b096da72b1b4e2605ccc314952bca4e`.
- Thử lại bước ghép trace brief riêng và trace sinh với 6 hồ sơ đã lưu từ hai lô trước. Nhận 6/6 hồ sơ đúng và từ chối 55/55 biến thể hỏng nguồn. Đây là kiểm thử bước đối soát. Không tính vào điểm nghiệm thu.

## Độ ổn định Gemini

**Chưa đề nghị chạy lại #353.** Từ 15:00 đến 16:46:11, số liệu dự án dùng chung ghi 53 lượt GenerateContent, gồm 49 phản hồi HTTP 200, 4 lỗi 503 và 0 lỗi 429. Các lần đọc lúc 16:29, 16:34 và 16:46 đều cho cùng tổng số. Billing tắt, còn 447/500 lượt theo số liệu nhận được. Không có lượt thăm dò hay cấp quyền chạy lô mới.

| Log nghiệm thu | HTTP 200 | HTTP 503 | Bước trả 503 |
|---|---:|---:|---|
| [af183b6b](staging-af183b6b.md) | 37 | 2 | Góp ý kịch bản, Critic Story Plan |
| [9f52efde](staging-9f52efde.md) | 3 | 2 | Lập Story Plan, tạo dàn cảnh |

Hai lô trên đã nằm trong số liệu chung. Dự án có thêm 9 lượt HTTP 200 ngoài hai lô. Khoảng ghi nhận sử dụng gần nhất của `gemini-3.5-flash-lite` kết thúc lúc 16:08:52. Hơn 37 phút sau đó chưa có mẫu mới để đánh giá khả năng phục hồi. Số liệu có thể trễ. Kiểm tra HTTPS chỉ đánh giá triển khai ứng dụng. Không suy ra Gemini ổn định từ kết quả đó.

## Điều kiện còn lại

1. Kiểm tra lại các mẫu sử dụng Gemini phát sinh tự nhiên trong Cloud Monitoring và log hiện có. Đối chiếu lỗi 503, 429 và phản hồi thành công, không suy ra dịch vụ đã phục hồi từ khoảng trống dữ liệu.
2. Báo người giao việc trước khi chạy lại staging. Trước lượt gửi đầu tiên, đối chiếu SHA đang phục vụ, image ID, mã ứng dụng, cấu hình QA, Langfuse, SQLite tạm, hạn mức dùng chung ít nhất 96 lượt và billing tắt. Nếu SHA đổi, kiểm lại phần thay đổi và khóa lại bộ chạy trước khi tiếp tục.
3. Khi đủ điều kiện, mở sáu dự án mới với Gemini Developer `gemini-3.5-flash-lite`, mỗi brief một lượt. Tối đa 16 yêu cầu mỗi ca gồm thử lại, 180 giây/yêu cầu. Ước tính 150–300 nghìn token, 20–35 phút chưa tính chấm. Dừng khi lỗi lặp, thiếu nguồn, không đối soát đủ trace, quota thiếu, sai SHA hoặc có nguy cơ gọi trùng. Không bù hay gộp với [lô trước](staging-9f52efde.md).
4. Chấm [v1](../../evaluations/screenplay-quality-rubric-v1/README.md) và [v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) riêng. Cần 6/6 liền mạch theo v1, 58/58 mốc, 13/13 điểm dừng, A/B đạt 5/5 ở từng tầng dàn cảnh áp dụng, Writer và PDF. Xác nhận 6 PDF đúng phiên bản và thứ tự khối, không lặp thoại, mục tiêu 120–180 giây mỗi phim. Tách ước tính khỏi đọc diễn có bấm giờ. Chấm riêng nguồn, nghĩa, nhãn và góp ý thực sự hiển thị cho #356.
