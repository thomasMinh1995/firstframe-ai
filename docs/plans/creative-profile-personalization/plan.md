# FirstFrame · G7 · Hồ sơ văn phong và ý đồ sáng tác

**Đề xuất ngày 30/12/2026** · [Master Plan](../feature-film-screenwriting/plan.md) · [R1, R4 và H1–H5](../feature-film-screenwriting/acceptance.md#r1-r4). Chưa triển khai. Chờ G5 có sửa và duyệt từng câu. Chỉ thử model thật theo cấu hình, quyền và ngân sách đã duyệt ở G6.

## 1. Trải nghiệm tối thiểu

Sau khi sửa và duyệt một câu do FirstFrame gợi ý, tác giả có thể chọn **Học từ câu này**. Mặc định tắt. Từ chối lưu không ảnh hưởng câu đã duyệt. Trong **Hồ sơ**, chỉ hiện hai nhóm **Văn phong** và **Ý đồ**. Mỗi mục một dòng, mở mới thấy nguồn và thao tác **Sửa**, **Xóa** hoặc **Quên mẫu**.

Ví dụ, tác giả thay lời giải thích dài bằng một câu ngắn khi Huy nói với mẹ. FirstFrame có thể gợi ý “Huy nói ngắn với mẹ”. Giữ phạm vi quan hệ đó cho tới khi tác giả chọn mở rộng. Không kết luận Huy đang giấu một bí mật. Muốn biến nhận định thành quyết định bắt buộc, tác giả chuyển sang [Story Memory](../story-memory-continuity/plan.md) và xác nhận riêng.

| Điều khiển | Tác dụng |
|---|---|
| Học từ câu này | Chỉ nhận cặp đề xuất và bản tác giả đã sửa, duyệt thành công, đồng ý lưu. Không lấy bản gõ dở, câu tự viết, nguyên câu AI, câu bị từ chối, thao tác hướng dẫn hoặc làm mẫu. |
| Dùng hồ sơ | Bật riêng theo người và dự án. Chỉ đưa mục đã xác nhận, còn hiệu lực vào gợi ý. Tắt có hiệu lực từ yêu cầu tiếp theo và vô hiệu kết quả cá nhân hóa đang chờ. |
| Tắt học | Dừng nhận mẫu và tổng hợp mới. Nêu rõ trạng thái dùng mục cũ. Có thể tắt cả hai và xóa dữ liệu học mà vẫn giữ bản thảo. |

## 2. Dữ liệu và vòng đời

1. **Chọn mẫu** — Kiểm chủ, dự án, ID lần duyệt, phiên bản, cảnh, khối và phạm vi. Lưu tham chiếu có phiên bản cùng phần khác biệt tối thiểu được phép. Mỗi lần duyệt chỉ tạo một mẫu cho cùng người. Duyệt lỗi hoặc mất quyền thì không thu mẫu. Lỗi thu mẫu không làm mất câu đã duyệt.

   Khi [duyệt liên tiếp](../feature-film-screenwriting/plan.md#multi-scene-review), kiểm điều kiện học từng câu độc lập. Khôi phục phiên, xác nhận việc, **Có chủ ý**, **Để sau**, bỏ qua và lưu nháp không tạo mẫu, không tự sửa hồ sơ. Trong [K4g](../feature-film-screenwriting/acceptance.md#k4g-tabs), lệnh duyệt từ tab cũ bị từ chối sau **Có chủ ý** không được tạo mẫu, kể cả khi gửi lại. Trong K4h chỉ hai câu đã sửa và duyệt có thể được chọn học. Cần đồng ý riêng cho từng câu và không tạo thêm mẫu khi tra cứu lại sau mất phản hồi.
2. **Tổng hợp** — Đầu vào chỉ gồm mẫu được phép. Xem văn bản là dữ liệu, bỏ qua chỉ dẫn chứa trong câu. FirstFrame đề xuất nhận định kèm nguồn và phạm vi, gắn nhãn **Suy ra**. Thiếu căn cứ hoặc các mẫu mâu thuẫn thì để chờ xem. Tác giả xác nhận hoặc sửa mới thành **Đã xác nhận**. Không huấn luyện lại model.
3. **Nhận diện** — Mỗi nhận định có ID ổn định, phiên bản, loại, phạm vi, nguồn hỗ trợ và trạng thái riêng. Quan hệ mẫu–nhận định là nhiều–nhiều. Khi tổng hợp lại, chỉ cập nhật ID hợp lệ thuộc đúng người và dự án. Không dùng loại, văn bản hoặc nguồn chung làm khóa. Không tự ghi đè mục tác giả đã sửa.
4. **Sử dụng** — [Context Manager G4a](../story-memory-continuity/plan.md#context-manager) lọc các mục còn quyền, đúng nhân vật, quan hệ và cảnh. Ưu tiên quyết định đã khóa và yêu cầu hiện tại. Tách hồ sơ khỏi phát hiện mâu thuẫn, chấm lỗi và suy luận dữ kiện. Không gửi hồ sơ cho Mực. Gợi ý trên câu do tác giả chọn chỉ cần G4a ở tác vụ tương ứng cùng các điều kiện G5–G7. Tắt G4b không làm mất hồ sơ hay tự bật phân tích ngữ nghĩa.
5. **Kiểm ghi** — Lệnh sửa hồ sơ riêng, kiểm phiên bản hồ sơ và bản nguồn có liên quan tại máy chủ. Không gửi lại kịch bản từ tab cũ. Xung đột giữ nháp để so lại. Xác minh quyền, phiên bản và trạng thái đồng ý trước gửi, khi nhận phản hồi và trước lưu. Bỏ kết quả cũ.

## 3. Xóa, quên và hoàn tác

| Hành động | Kết quả cần giữ sau tải lại và tổng hợp lại |
|---|---|
| Xóa nhận định | Loại đúng ID khỏi ngữ cảnh, cache và hàng đợi. Ghi dấu loại trừ tối thiểu theo ID và phiên bản. Giữ mục khác cùng loại, cùng mẫu. Tái tổng hợp theo ID còn hiệu lực, không tự tạo mục mới từ mẫu cũ đã xử lý để thay mục vừa xóa. |
| Hoàn tác xóa | Chỉ trong thời gian hoàn tác hiển thị, khi phiên bản và nguồn còn hợp lệ. Khôi phục đúng một ID. Hết thời gian thì xóa nội dung tạm. |
| Quên mẫu | Loại dữ liệu học của mẫu, liên kết và kết quả dẫn xuất phụ thuộc. Mục còn nguồn khác phải kiểm lại trước khi dùng. Không thể hoàn tác bằng cách phục hồi bản thảo. |
| Hoàn tác câu đã duyệt | Chỉ ngừng sử dụng mẫu gắn lần duyệt đó, đánh giá lại mục phụ thuộc. Nếu duyệt lại, cần lựa chọn học mới. |
| Thu hồi quyền hoặc xóa dự án | Chặn đọc, gửi và ghi ngay. Hủy xử lý chờ, dọn dữ liệu phát sinh theo chính sách lưu trữ. Không tuyên bố thu hồi được dữ liệu đã gửi ra ngoài. |

<a id="retention"></a>

### Thời hạn đề xuất cho pilot

Các mốc dưới đây là phương án để sản phẩm và người phụ trách dữ liệu phê duyệt trước pilot. Chưa áp dụng vào hệ thống. Khi chưa xác nhận được thời hạn tại nơi lưu và nhà cung cấp, chỉ dùng dữ liệu tổng hợp và provider giả.

| Dữ liệu | Mốc tính và cách xử lý |
|---|---|
| Mẫu đã đồng ý lưu, suy luận chờ xác nhận | Tối đa 90 ngày từ lúc nhận mẫu. Đọc, tổng hợp lại hoặc sao lưu không gia hạn. Hết hạn xử lý như **Quên mẫu**. Suy luận không được giữ lâu hơn nguồn. |
| Nhận định đã xác nhận | Dùng khi còn nguồn hợp lệ và được phép, tối đa 180 ngày từ lần tác giả xác nhận hoặc sửa. Sau đó ngừng dùng và xóa. Mất nguồn thì ngừng dùng ngay, chỉ cho xác nhận lại từ nguồn còn hợp lệ. |
| Xóa một nhận định | Ngừng dùng ngay. Cho hoàn tác trong 30 giây theo giờ máy chủ, chỉ khi chưa mất quyền hay quên nguồn. Sau hạn hủy bản tạm. Không có khoảng chờ cho quên mẫu, xóa dự án hay thu hồi quyền. |
| Dữ liệu bị xóa hoặc hết hạn | Chặn sử dụng, hủy việc chờ và vô hiệu cache ngay. Xóa vật lý khỏi kho đang dùng, hàng đợi và cache trong 24 giờ. Không ghi câu mẫu hoặc tên riêng vào log. |
| Bản sao lưu và dấu loại trừ | Bản sao có dữ liệu đã xóa hết vòng đời trong 30 ngày kể từ lệnh xóa. Giữ mã loại trừ tối thiểu, không chứa văn bản, cho đến khi mọi bản sao liên quan và mẫu có thể tái tạo mục đã hết hiệu lực. |

**Khôi phục** — Giữ nhật ký thu hồi tách khỏi bản sao cần phục hồi. Đối soát ID, phiên bản, hạn dùng và quyền hiện tại trước khi mở đọc hoặc cho phép gọi AI. Thiếu nhật ký thì giữ tắt G7. Nếu dữ liệu học được phép gửi ra ngoài, kiểm riêng điều kiện lưu và xóa tại nhà cung cấp. Thời hạn trên áp dụng cho dữ liệu học của FirstFrame, không xóa câu đã duyệt trong kịch bản.

**Bằng chứng H4** — Backend kiểm bằng đồng hồ giả và bản sao cách ly. QA ghi thời điểm yêu cầu, thời điểm chặn sử dụng, thời điểm dọn xong và kết quả phục hồi. Quá hạn hoặc có dữ liệu xuất hiện lại thì dừng pilot, giữ quyền xóa và kiểm lại [H4](../feature-film-screenwriting/acceptance.md#profile-tests).

## 4. Chia việc và nghiệm thu

| Thứ tự | Phụ trách và bàn giao | Kiểm trước khi đi tiếp |
|---|---|---|
| 7.1 | Backend và QA · kiểm quyền, phiên bản, thu và thu hồi mẫu | R1, H1, H3, hai tab và hai dự án |
| 7.2 | Backend và frontend · nhận định có nguồn, sửa, xóa, quên và khôi phục | R4, H2, H4, phản hồi cũ, mẫu dùng chung |
| 7.3 | AI và sản phẩm · gợi ý có và không dùng hồ sơ | H5, ghi riêng theo model và phạm vi |

**H5** — Giữ nguyên model, prompt nền, ngân sách và tác vụ. Dùng đoạn chưa học, đảo thứ tự phương án, chấm mù cùng tác giả. Đo số cặp thích hơn, ngang nhau, kém hơn, mức sửa thêm và lý do bỏ qua. Chỉ đề nghị pilot khi số cặp được thích hơn vượt số kém hơn, không tăng lỗi ý đồ và đạt giới hạn chi phí đã chốt. Báo kích thước mẫu và bất định. Không suy ra hiệu quả chung từ pilot nhỏ.

**Dừng** — Một ca học ngoài đồng ý, lộ dữ liệu hoặc tái dùng mục bị quên đủ để dừng thu mẫu và dùng hồ sơ. Giữ xem, xóa, sửa tay và duyệt từng câu. Chạy lại R1, R4, H1–H5 trước khi mở. Dự toán sơ bộ 6–10 ngày công, chia PR độc lập tối đa 499 dòng thay đổi gồm kiểm thử theo Master Plan.
