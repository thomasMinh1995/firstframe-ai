# Chiếc khóa kéo · Nghiệm thu qua giao diện staging

Ngày 13/12/2026 · [#352](https://github.com/thomasMinh1995/firstframe-ai/issues/352) · [Bản dcce5bc](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49067082525/job/150932137663)

**Xuất đúng bản đã chọn. Liền mạch trượt ở cảnh 1 ngay khi sinh dàn cảnh.** PDF giữ nguyên cả điểm sai. Kiểm thử này ghi nhận một lượt qua giao diện, nằm ngoài sáu lượt mới của #353.

[Ảnh động 9 bước](assets/staging-352/steps.gif) · [Nhập brief](assets/staging-352/brief.jpg) · [Bản đọc và câu kết](assets/staging-352/export.jpg)

## Cách kiểm lại

1. Xác nhận cả hai image dùng `dcce5bc224ad89ea49161fc6aa04ab62f1384f0e`. HTTPS trả 200 ở trang chủ và health, 401 khi chưa đăng nhập vào API riêng. Kiểm billing Gemini tắt, Langfuse hoạt động. Dùng Gemini 3.5 Flash-Lite, 180 giây, 24 yêu cầu mỗi lượt và tối đa 4.096 token đầu ra mỗi yêu cầu.
2. Đăng nhập Google thường trên [Workspace](https://firstframe-staging.34.124.205.130.nip.io/workspace). Tạo dự án mới. Nhập đúng tên, ý tưởng, năm giới hạn và tiếng Việt của [brief v1](../../demo/evaluations/family-short-film-golden-v1/cases.json). Để trống ô giây để giữ 2–3 phút theo brief.
3. Chọn **Tùy chọn tạo nháp tự động** rồi **Tạo bản nháp mới**. Không nhập câu trả lời, sửa tay, góp ý hoặc chọn dàn cảnh cũ. Không có yêu cầu làm rõ. Nháp 1 tạo lúc 11:40:10 giờ Việt Nam.
4. Tải lại khi đang góp ý cảnh 1. Vẫn là Nháp 1 cùng giờ tạo, đã viết 2/2 cảnh và đang góp ý cảnh 2. Không tạo lại lượt. Giao diện báo góp ý chưa hoàn tất.
5. Nhận cả hai cảnh, mở **Đọc & xuất** và chọn **Chọn bản đã đọc & tải PDF**. Mở PDF, đọc từng khối, kiểm người nói và dấu, đối chiếu snapshot đã nhận với bản chọn.
6. Chỉ đọc checkpoint của đúng dự án QA và [metadata Langfuse](golden-run-evidence.md). Chạy [phiếu metric v1](metric-v1.md) ở máy QA. Giữ ID, nội dung trace và tệp thô ngoài Git. Khôi phục cấu hình AI tắt sau kiểm.

## Kết quả kỹ thuật

- 17,8 giây từ tạo nháp đến trạng thái sẵn sàng. 18 yêu cầu, có 17 phản hồi đối chiếu được 17/17 giá trị băm. 21.044 token đầu vào, 2.884 đầu ra trên các phản hồi có số liệu. Langfuse ước tính khoảng 0,01352 USD theo giá tham khảo. Dự án Gemini không gắn billing. Không suy ra token của lần lỗi.
- Yêu cầu 18 trả HTTP 429 khi góp ý cảnh 2. Không có HTTP 400 được ghi nhận. Hai cảnh đã lưu trước lỗi, lượt kết thúc ở trạng thái sẵn sàng kèm cảnh báo. Không coi lượt góp ý là hoàn tất.
- 36 quan sát cùng trace, release và môi trường. Đủ 6/6 bước xác minh. Kiểm cắt hoàn tất lúc 11:40:20,948 trước lần Writer đầu tiên lúc 11:40:20,978. Kiểm chạy đúng lúc nhưng bỏ sót lỗi nội dung.
- PDF một trang, 15/15 khối khớp thứ tự gồm 14 hành động và một lời thoại. Dấu tiếng Việt và tên người nói đọc được. SHA-256 PDF khớp trace, `8237e7b2acfdc2d1cdb0793d693fd5328c9714205e474fb9330555ee6000f917`.

## Đọc theo metric v1

| Bước | Cảnh 1 | Cảnh 2 |
|---|---|---|
| Story Plan | Mở ghi hai lần kéo rồi dừng tay. | Ba gỡ vải, chà nến, cùng thử rồi hỏi. Mai chưa đáp. |
| Đề xuất thô | “Cô kéo khóa sang phải hai lần” rồi “Mai kéo giật nhẹ”. Thừa một lần. | Thiếu câu hỏi cuối. |
| Đề xuất sau sửa và bản áp dụng | Trượt. Giữ thao tác thừa, kiểm dàn cảnh không báo lỗi. | Đạt. Hệ thống khôi phục câu hỏi của ông Phúc, không sinh lại danh sách. |
| Writer và PDF trang 1 | Trượt. Khối 4 kéo hai lần, khối 6 kéo tiếp, đến khối 7 mới dừng. | Đạt. Khối 2–6 gỡ, chà, giữ và thử. Khối 8 là ông Phúc hỏi “Mấy giờ con đi?”. Cắt ngay. |

Lỗi xuất hiện ở `scene_generation`. Reviewer trả kết quả trống. Trong `hand_stop_problem`, hai câu mở đầu bằng động từ kéo được đếm thành hai thao tác dù câu đầu đã chỉ hai lần. Cần kiểm tổng số lần theo cụm hành động, tránh đếm danh từ “khóa kéo” hoặc đếm “kéo giật” hai lần. Khi sửa cảnh 1 phải giữ cảnh 2 đã đạt và kiểm lại điểm nối.

- **Mở–thân–kết rõ.** Khóa mắc dẫn tới ba ngồi giúp và chỉ sau khi thử xong mới hỏi giờ đi.
- **Chuyển biến rõ.** Cảnh 2 khối 4–5, Mai từ tự xoay xở chuyển sang giữ va-li cho ba, rồi hai người cùng thử.
- **Thoại và khoảng lặng có dấu hiệu.** Cảnh 1 im lặng. Một câu cuối đúng vai nhưng các cử chỉ nghiêng mặt, hạ vai còn chung chung.
- **Câu kết và nhịp có dấu hiệu.** Khối 6–8 dẫn đến câu hỏi nhưng diễn tiến trước đó còn nhanh.
- **Ước lượng 49–75 giây, ngắn hơn 120–180 giây.** Xếp đồ 10–15, cầm khóa và kéo đến khi dừng 12–18, ba ngồi và gỡ 10–15, chà nến và thử 12–19, nhìn và hỏi 5–8 giây. Đây là ước lượng theo động tác và khoảng nghỉ, chưa có diễn viên bấm giờ.

## Khôi phục sau kiểm

Ở [lần triển khai lại để tắt AI](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49067082525/job/150934693665), ổ hệ thống đầy 98% khi giải nén image. Proxy tạm ngừng. Persistent Disk dữ liệu chỉ dùng 6%.

1. Phân biệt ổ gốc với ổ chứa SQLite bằng `df -h`. Đối chiếu tên image, SHA của release hiện hành, dự phòng và container đang dùng trước khi dọn.
2. Chỉ bỏ 12 image FirstFrame có thể dựng lại thuộc sáu SHA cũ. Giữ bản hiện hành và dự phòng, không đụng tới volume. Khởi động lại Compose với AI tắt. Ổ gốc còn 6,5 GB.
3. Kiểm lại HTTPS, trạng thái AI tắt và khóa vắng mặt trong backend. SQLite mở chỉ đọc trả `quick_check = ok`. Workspace vẫn giữ dự án, câu kết và mục PDF đã chọn.
4. [Chạy lại deploy tự động](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49067082525/job/150936480726) cùng SHA để cấu hình tắt có hiệu lực qua quy trình chuẩn. Trước các đợt sau cần kiểm dung lượng ổ gốc và tránh khôi phục cấu hình bật Gemini ngoài đợt QA.
