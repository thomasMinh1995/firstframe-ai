# FirstFrame AI — Thiết kế Workspace

FirstFrame giúp người viết Việt Nam phát triển trải nghiệm của mình thành kịch bản phim ngắn. Tác giả mang theo ý đồ qua từng bước, biết quay về đâu khi câu chuyện lệch hướng, và quyết định phương án nào đi vào bản đang viết. FirstFrame hỗ trợ bằng câu hỏi, bằng chứng và đề xuất có thể xem lại.

## Bố cục và câu chữ

- Đưa nội dung của bước đang làm lên trước. Dùng khoảng trắng và đường ngăn để nhóm thông tin. Dùng một panel chính khi cần tách vùng đọc hoặc soạn, rồi chia các phần bên trong bằng tiêu đề và đường kẻ mảnh.
- Viết ngắn ở điều hướng, nút và trạng thái. Bắt đầu nhãn nút bằng động từ và nêu đích hoặc đối tượng, như **Mở cảnh trong Dàn cảnh** và **Tải lại PDF bản đã chọn**. Đặt thao tác chính cạnh trạng thái giải thích vì sao cần thao tác đó.
- Giữ đủ chữ ở kịch bản, câu trả lời của tác giả, trích dẫn, phiên bản và đối chiếu trước khi nhận thay đổi. Thu gọn tiến trình đã hoàn tất, chi tiết nguồn và công cụ ít dùng khi người viết vẫn thấy được bước tiếp theo.
- Hiện **Đang lưu…** và **Đã lưu** ở thanh lưu của dự án. Với nháp riêng, đặt một trạng thái lưu cạnh phần đang chỉnh. Dùng **Bản hiện tại**, **Bản lịch sử**, **Bản nháp Firstframe** và **Bản đang viết** để nhận diện bản đang nói tới. Đặt cảnh báo và lối xử lý cạnh nội dung liên quan.

### Sáu bước và cách gọi

| Nhãn điều hướng hiện tại | Nội dung xuất hiện trước |
| --- | --- |
| **Chất liệu** | Ô **Khoảnh khắc, kỷ niệm hoặc tình huống của bạn** và một ví dụ cụ thể. Khi bật bộ chọn, đặt ngôn ngữ sáng tác ngay trước ô ý tưởng. Đặt giới hạn và tên dự án ở phần sau. |
| **Làm rõ** | Điều FirstFrame đã hiểu, rồi tới các câu tác giả có thể quyết định. |
| **Story plan** | Tóm tắt và các mốc **Mở đầu**, **Phần giữa**, **Kết thúc**. |
| **Dàn cảnh** | Danh sách cảnh. Khi bắt đầu, hiện bộ chọn **Story plan nguồn**. |
| **Viết & sửa** | Cảnh và nội dung đang viết. Mở góp ý, hình phác và phương án theo nhu cầu. |
| **Đọc & xuất** | Bộ chọn phiên bản và toàn văn bản đã lưu. Đặt xác nhận xuất sau nội dung đọc. |

Dùng cùng tên bước trong điều hướng, tiêu đề và hướng dẫn. Gọi đúng nhãn thao tác, ví dụ **Tạo khung truyện**, **Story plan nguồn** và **Đọc & xuất PDF**.

## Giao diện và ngôn ngữ sáng tác

- Bộ chọn trên đầu trang có hai lựa chọn **Tiếng Việt** và **English**, luôn dùng được khi AI đang chạy. Mỗi màn hình có một bộ chọn. Đổi tại chỗ, giữ nguyên vị trí viết, dự án và yêu cầu đang chạy.
- Trong **Chất liệu**, đặt `#response-language` trước ý tưởng. Nút **?** giải thích phạm vi. Từ ý tưởng, Tab đi đến nút làm rõ. Khi yêu cầu chưa đủ căn cứ, đưa tiêu điểm về bộ chọn để tác giả có thể chọn tay mà vẫn giữ nội dung.
- Tách **Bản này** khỏi **Lần viết tiếp theo**. Dùng dự báo do API trả về sau khi lưu. Hiện trạng thái lưu, lỗi hoặc chưa xác định nếu thiếu dự báo. Khi tự nhận diện ở bước viết cảnh, ghi **Theo ý tưởng của bản nguồn**. Nháp đang chạy vẫn hiện tiếng đã chốt lúc bắt đầu.
- Chỉ đổi nhãn quanh văn bản khi đổi giao diện. Giữ nguyên câu trích, tên người nói và lời đã nhập, kể cả khi hai thứ tiếng cùng xuất hiện. Khi nhận thay đổi, kiểm bản nguồn và đích. Khi tải lại PDF, dùng đúng lần chọn đã lưu.
- Dùng nhãn Việt theo nhóm tính năng trong `*Copy.ts`, kèm giá trị Anh và cùng tham số đánh số. Dùng `useLabels` trong thành phần client và `labelsFor` trong hàm thuần. Chỉ dịch văn bản hệ thống. Không dùng nội dung tác giả làm khoá. Lưu mã lỗi, định dạng lại khi hiển thị.
- Kiểm danh mục bằng `pnpm test`. Chạy `node tests/ui-language.browser.cjs` với bản bật và thêm `--disabled` với bản tắt. Chỉ dùng server QA local và Playwright. Đặt `TOUR_TEST_URL` theo cổng thử. Với bản bật, chạy thêm `node tests/writing-language.browser.cjs` theo [hướng dẫn kiểm tra](docs/setup/bilingual-writing.md).

## Điều hướng và quản lý dự án

- Đặt **Hướng dẫn sử dụng** cạnh **Bản đã lưu** trên thanh chàm. Ở màn hẹp, giữ tên truy cập cho nút **?**. Khi đổi hoặc tạo dự án thành công bằng bàn phím, đóng bộ chọn và trả tiêu điểm về nút mở nếu người viết chưa chuyển đi.
- Ở bước **Chất liệu**, đặt **Cùng làm rõ ý tưởng** ngay sau ô nhập, trước các trường tùy chọn. Khi đã làm rõ, giữ lối quay lại các lựa chọn. Từ 1200 px, đặt **Phần cần sửa** bên phải trang viết. Dưới mốc này, đưa công cụ xuống sau nội dung.
- Trên desktop, giữ danh sách bước trong thanh điều hướng. Trên mobile, hiện tên bước hiện tại cạnh **Đổi bước**. Một thao tác mở đủ sáu bước. Cho thấy bước nào đã có nội dung để mở. Khi chọn, thu danh sách và đưa tiêu điểm tới đúng bước.
- Ô **Phần cần sửa** hoặc **Phần cần xem** trên mobile mở thẳng vùng đã chọn. Dành màn đầu cho nội dung. Ở dự án mới, giữ toàn bộ ô nhập ý tưởng trong màn hình kiểm thử 320 × 900 px.
- Đặt **Dự án mới**, bộ chọn và nơi lưu cùng khu vực **Dự án**. Trong Không gian viết và Bản đã lưu, dùng **Dự án lưu trên máy đang chạy FirstFrame.** cho chế độ cục bộ và **Dự án lưu theo tài khoản Google.** cho chế độ Google. Giữ tên tài khoản dài đọc được, cùng thao tác đăng xuất và cảnh báo xác nhận lại phiên.
- Đặt **Xem dự án mẫu** ở trạng thái chưa có dự án và cạnh ô ý tưởng của dự án mới. Mở mẫu trong thẻ riêng để giữ phiên viết. Đặt **Công cụ** ở cuối Không gian viết và Bản đã lưu. Trang này gom demo nội bộ, đánh giá dataset và prototype. Trong chế độ Google, khu vực công cụ dành cho quản trị viên.

## Làm rõ và khung truyện

- Dùng cùng thứ tự từ trên xuống cho mắt đọc và phím Tab. Mỗi mốc hoặc cảnh có một số bên lề. Đánh dấu số đang thao tác bằng chữ đào trên chàm. Đặt tiêu đề **Mạch truyện** màu kem và số mốc màu đào trên thanh chàm.
- Ở **Làm rõ**, dùng nhãn câu hỏi 16 px, đặt trạng thái quyết định cạnh ô nhập. Phân biệt phần AI đề xuất bằng nhãn và đường viền chàm. Trên màn hẹp, giữ lối đổi bước, xem tiến độ và thao tác chính phía trên nội dung.

- Đặt phần FirstFrame đã hiểu trước câu hỏi. Gắn **Bạn đã quyết** hoặc **Còn mở cho Firstframe đề xuất** với từng câu. Tách gợi ý AI và câu trả lời của tác giả bằng nhãn rõ ràng. Đặt **Tạo khung truyện** cạnh số lựa chọn đã quyết và còn mở. Khi đã có bản, cho tạo đề xuất riêng để đọc trước khi chọn nhận.
- Đặt tóm tắt và các mốc chính trước tiến trình đã hoàn tất. Cho mở lại tiến trình. Giữ trạng thái đang chạy hoặc lỗi gần thao tác tiếp theo. Mỗi mốc có đường sửa riêng. Đưa nhận xét hiện hành tới mốc liên quan khi trích dẫn còn khớp, kèm lối xem góp ý đầy đủ.

## Dàn cảnh và tạo nháp

- Đặt danh sách cảnh trước biểu mẫu gợi ý. Trên thẻ, ưu tiên tên cảnh, mục tiêu và điều cần giữ hoặc tránh. Khi chưa có mục tiêu, dùng đóng góp hoặc diễn tiến để nhận diện cảnh. Thu gọn biểu mẫu gợi ý, giữ nội dung đang nhập, và cho bật hình phác đã giữ khi cần. Khi chưa có cảnh, giữ cả lối tự thêm và lối nhận gợi ý.
- Giữ nhãn **Story plan nguồn** và mục chọn ngắn, ví dụ **Bản đang lưu** hoặc **Bản lịch sử 1**. Đặt tên phim, thông tin bản và ngày giờ đầy đủ bên dưới. Với bản đang lưu, ghi rõ **Dự án cập nhật**. Dùng đúng ID nguồn đã chọn khi bắt đầu dàn cảnh.
- Với lượt tạo nháp, hiện bước đang chạy và phần đã lưu ngay đầu, kể cả khi xem tiến độ dạng thẻ. Tách trạng thái đang xử lý, chờ tác giả và có thể tiếp tục. Đặt **Tiếp tục làm rõ** hoặc **Tiếp tục bước chưa gửi** cạnh trạng thái phù hợp. Mở câu hỏi đưa tiêu điểm đến chỗ trả lời. Việc gửi tiếp do tác giả quyết định.
- Trong ô **Lượt tạo đã lưu**, dùng số lượt và trạng thái, ví dụ **Nháp 2 · Sẵn sàng**. Giữ ngày giờ đầy đủ của lượt đang xem ngay bên dưới.
- Cạnh nút nhận nháp, hiện riêng **Bản nháp Firstframe** và **Bản đang viết** ở cả tiến độ lẫn phần đọc. Nói rõ bản đang viết cũ được giữ trong lịch sử. Chỉ đưa bản nháp vào bản đang viết khi tác giả chọn nhận.

## Viết, góp ý và quay về nguồn

- Dùng cùng thứ tự và kiểu chữ của tiêu đề cảnh, tên người nói và lời thoại ở trình viết, bản nháp, bản đã lưu, trình đọc và phần đối chiếu. Tên người nói in đậm, căn giữa và đứng trên lời thoại. Giữ dấu tiếng Việt, dấu câu và xuống dòng của tác giả.
- Mỗi góp ý có **Nhận xét**, **Trích dẫn**, **Tác động có thể có** và **Hướng xử lý** theo thứ tự đó. Giữ nguyên lời trích, người nói và nguồn. Đặt cảnh báo thiếu căn cứ ngay cạnh trích dẫn. Dùng gợi ý đã lưu khi có, hoặc chỉ tới thao tác phù hợp đang khả dụng. Để tác giả tự sửa, yêu cầu phương án hoặc giữ cách viết hiện tại.
- Từ cảnh hoặc góp ý, mở đúng trường Chất liệu, câu trả lời Làm rõ, mục khung truyện, cảnh Dàn cảnh hoặc đoạn kịch bản khi xác minh được nguồn hiện hành. Khi nguồn đã đổi hoặc thuộc bản cũ, mở bản nguồn đã giữ để đối chiếu. Nút **Về cảnh đang viết** đưa tác giả về cảnh khởi hành. Điều hướng giữ nội dung đang soạn và chỉ đổi vùng hiển thị, tiêu điểm.
- Dùng **Cần đối chiếu** kèm phần đã đổi và phạm vi bị ảnh hưởng. Ý đồ hoặc khung truyện dùng chung thay đổi thì báo cả bản. Dàn cảnh đổi thì chỉ ra trường và cảnh tương ứng khi xác định được. Với dữ liệu cũ thiếu chi tiết, báo ở mức nguồn phiên bản đã khác. Cảnh báo dựa trên khác biệt nội dung.
- Đặt phạm vi ngay trên nút tạo phương án. Hiện số và tiêu đề cảnh, rồi số đoạn, loại nội dung và trích đoạn nếu sửa theo đoạn. Áp dụng cùng cách trình bày khi bắt đầu từ góp ý. **Xem trước khi áp dụng** mở phần trước và sau của đúng phạm vi. Cho **Quay lại** để đọc hoặc chỉnh tiếp. Đặt **Dùng phương án và lưu** trong bước xác nhận. Khi nguồn hoặc phương án thay đổi, yêu cầu xem lại trước khi xác nhận.

## Đọc & xuất PDF và Bản đã lưu

Dùng chung cách trình bày phiên bản ở hai màn. Giữ nhãn ô chọn gọn, như **Hiện tại · Bản 3** và **Lịch sử · Bản 2**. Bên dưới, hiện **Đang đọc** cùng loại bản và cụm **Phiên bản n** liền nhau. Đặt ngày giờ đầy đủ theo định dạng Việt Nam trên dòng riêng, rồi tên phim, số cảnh và phiên bản Dàn cảnh. Với bản hiện tại, ghi **Dự án cập nhật** cạnh thời điểm. Dùng danh sách phiên bản ở Bản đã lưu trên desktop và ô chọn trên mobile.

1. **Mở trình đọc.** Từ màn Viết, nút **Đọc & xuất PDF** mở bước **Đọc & xuất** và đưa tiêu điểm tới trình đọc. Đặt **Bản để đọc và đối chiếu** ngay trước ô chọn toàn chiều rộng. Trình đọc dùng một panel viền mảnh, bo góc `10px` và bóng nhẹ. Khoảng đệm `24px` trên desktop, `16px` từ `760px` trở xuống.
2. **Đọc toàn văn theo thứ tự cảnh.** Đánh số cảnh, ngăn bằng đường kẻ mảnh và giữ các khối theo thứ tự. Cho dòng dài tự ngắt. Đặt **Nguồn dàn cảnh và ý đồ đi cùng bản này** trong mục mở khi cần. Cho đọc kèm ảnh đã giữ khi chúng khớp bản đang xem.
3. **Xác nhận và tải.** Đặt **Chọn bản đã đọc & tải PDF** sau toàn văn. Chốt đúng bản vừa xem, kèm tên phim của bản đó. Khi trùng một bản đã chọn, dùng lại bản đó để tải. Nếu chưa có tên phim, dùng tên tệp trung tính.
4. **Tải lại.** Dùng mục **Kịch bản đã chọn để xuất · các bản PDF đã giữ**. Ô chọn dùng **Phiên bản n**, thêm số thứ tự PDF khi trùng phiên bản. Khối **Đã chọn để xuất** hiện số phiên bản, ngày giờ đầy đủ trên dòng riêng và tên phim. **Tải lại PDF bản đã chọn** dùng đúng bản đã chốt kể cả sau khi sửa hoặc khôi phục. Với PDF kèm ảnh, dùng ảnh gắn với bản đã chốt và ghi chú tại cảnh nếu ảnh thiếu.
5. **Đối chiếu trong Bản đã lưu.** Giữ văn bản cảnh có thể bôi chọn và tách riêng nút **Xem dàn cảnh nguồn**. Mở đúng Dàn cảnh đã lưu cùng cảnh và đưa tiêu điểm tới phần nguồn nhìn thấy. Khi đóng, trả tiêu điểm về nút đã mở. Tách thao tác **Khôi phục kịch bản này** khỏi thao tác đọc nguồn. Giữ bản hiện tại trong lịch sử khi tác giả khôi phục.

### Trạng thái khi chọn bản xuất

| Trạng thái | Giao diện hướng dẫn |
| --- | --- |
| Có sửa chưa lưu | Nói rõ trình đọc đang dùng bản đã lưu. Tạm khóa chọn bản mới và hướng người viết lưu để dùng sửa mới. Các PDF đã chốt vẫn tải lại được. |
| Thiếu tên cảnh, nội dung khối hoặc người nói | Chỉ đúng cảnh còn thiếu. Với bản hiện tại, mở lại cảnh cần sửa. Với bản lịch sử, dẫn tới thao tác khôi phục ở Bản đã lưu. |
| Bản đọc đã đổi trong lúc lưu | Yêu cầu đọc lại bản mới trước khi chọn. |
| Chưa xác định được kết quả chọn nguồn | Đặt **Kiểm tra nguồn xuất kịch bản đã lưu** cạnh trạng thái. Chờ đối chiếu trước lượt chọn mới. |
| Đã chọn được nguồn và lượt tải PDF gặp lỗi | Giữ bản đã chọn và cho tải lại từ mục PDF đã giữ. |
| Đã đạt giới hạn số bản đã chọn | Nêu giới hạn bằng chữ và giữ lối đọc, tải lại các bản đã chọn. |

## Màu, kiểu chữ và khả năng tiếp cận

[Indigo & Peach](docs/plans/indigo-peach/plan.md) dùng chàm đậm cho đầu trang và bước đang chọn, đào trên chàm, giấy kem cho trang viết. Trên giấy, dùng nút chàm cho hành động chính, nền phụ hoặc liên kết để xem nguồn. Giữ nhãn **Cần đối chiếu** cùng cảnh báo, lý do và cách xử lý cùng lỗi. Chữ thường đạt ít nhất 4,5:1. Viền trường và viền tiêu điểm đạt ít nhất 3:1 so với nền liền kề.

| Vai trò | Biến CSS tại `:root` | Giá trị |
| --- | --- | --- |
| Khung và chữ sáng | `--indigo`, `--light` | `#202342`, `#fff9ef` |
| Nhấn trên chàm, khi trỏ | `--peach`, `--peach-hover` | `#ffba95`, `#ffd4ba` |
| Nền, giấy viết, nền phụ | `--background`, `--panel`, `--soft` | `#f5f3ef`, `#fffdf7`, `#eeedf6` |
| Chữ chính và chữ phụ | `--foreground`, `--muted` | `#20233d`, `#575969` |
| Đường ngăn, viền trường | `--line`, `--field` | `#dbd9d4`, `#777889` |
| Nút chính, khi trỏ, chữ | `--accent`, `--accent-hover`, `--on-accent` | `#383e79`, `#252b60`, `#ffffff` |
| Tiêu điểm trên giấy, trên chàm | `--focus`, `--peach` | `#5253ac`, `#ffba95` |
| Lỗi | `--accent-strong` | `#a33327` |

- Dùng nhịp `--space` 8 px, khoảng cách nhóm 16–32 px, bo góc `--radius` 5 px. Dùng `--shadow` cho thanh nổi, giữ trang viết phẳng. Dưới 761 px, đưa điều hướng vào thanh lưu.
- Dùng sans-serif hiện có cho điều hướng, nhãn, hướng dẫn và nút. Tiêu đề **Đọc toàn kịch bản đã lưu** dùng Georgia.
- Dùng `Courier New, monospace` cho kịch bản. Trên desktop, tiêu đề cảnh dùng `14px`, độ đậm `600`, giãn dòng `1.7`. Hành động và lời thoại dùng `14px`, giãn dòng `1.75`. Từ `760px` trở xuống, tiêu đề cảnh dùng `15px`. Hành động và lời thoại dùng `16px`, giãn dòng `1.65`. Dùng toàn chiều rộng cột cho lời thoại trên mobile. Chữ trong ô soạn từ `16px`.
- Giữ nhãn gắn với trường nhập và ô chọn. Dùng `role="status"` cho trạng thái lưu, tiến trình và phiên bản khi chúng cập nhật. Giữ viền tiêu điểm nhìn thấy được, kể cả khi cuộn tới bước, mở bảng nguồn hoặc đóng hộp thoại. Ưu tiên điều khiển gốc dùng được bằng bàn phím và vùng bấm ít nhất 44 px cho nút chính trên mobile.

## Checklist khi sửa Workspace

- Ở **320 px**, **390 px** và desktop, thử từ dự án mới tới Đọc & xuất. Dùng tên dự án dài, văn bản có dấu, nhiều dòng thoại và nhiều phiên bản. Kiểm tra tràn ngang, ô chọn, nội dung màn đầu và thao tác khi có lỗi.
- Mở góp ý từ một cảnh, đi tới đúng nguồn, đổi một trường rồi đối chiếu cảnh bị ảnh hưởng. Quay lại cảnh đang viết. Thử đọc một góp ý lịch sử hoặc trích dẫn thiếu căn cứ.
- Theo dõi một lượt tạo nháp từ đang chạy tới chờ tác giả và sẵn sàng nhận. Thử xem trước một đoạn và toàn cảnh. Xác nhận chỉ đưa đúng phương án đã xem vào bản đang viết.
- Đổi giữa bản hiện tại và bản lịch sử ở hai màn. Đối chiếu tên phim, ngày giờ, toàn văn và Dàn cảnh nguồn. Thử khi có sửa chưa lưu, khi thiếu nội dung và khi tải lại PDF sau một lần sửa.
- Dùng bàn phím để đổi bước, mở vùng nguồn, đóng và trở về đúng nút. Kiểm chế độ cục bộ và Google, gồm quyền truy cập Công cụ và liên kết mẫu.
- Dùng suite mobile `pnpm test:browser:screenplay-mobile` với fixture SQLite tạm. Xem thêm các suite Bản đã lưu và tài khoản Google trong workflow. [Ca mobile](frontend/tests/screenplay-mobile.browser.cjs) · [Workflow mobile](.github/workflows/screenplay-mobile.yml) · [Workflow Checks](.github/workflows/checks.yml)

## Nguồn đối chiếu trong repo

- [Điều hướng mobile](docs/plans/workspace-mobile-navigation/plan.md) · [Sáu bước](frontend/app/workspaceToolState.ts) · [Dự án và tài khoản](docs/plans/project-account-tools-ux/plan.md)
- [Làm rõ và khung truyện](docs/plans/clarification-story-plan-ux/plan.md) · [Danh sách cảnh](docs/plans/scene-outline-list-first/plan.md) · [Tiến độ tạo nháp](docs/plans/draft-progress-ux/plan.md)
- [Quay về nguồn](docs/plans/screenplay-source-navigation/plan.md) · [Nguồn thay đổi](docs/plans/source-change-status/plan.md) · [Góp ý](docs/plans/screenplay-feedback-ux/plan.md) · [Xem trước phương án](docs/plans/screenplay-revision-preview/plan.md)
- [Phiên bản](frontend/app/ScreenplayVersions.tsx) · [Trình đọc](frontend/app/ScreenplayReading.tsx) · [Bản đã lưu](frontend/app/SavedLibrary.tsx) · [Đối chiếu và tải PDF](frontend/app/screenplayExport.ts)
- [Nền, kiểu chữ và biểu mẫu](frontend/app/storyWorkspace.css) · [Kiểu trình đọc](frontend/app/screenplay.css) · [Kiểu trường chọn và tiêu điểm](frontend/app/workspaceForms.css)
- [Điều kiện chọn nguồn](frontend/tests/screenplay-selection-contract.cjs) · [Chọn và tải PDF](frontend/tests/screenplay-export.cjs) · [Fixture QA](backend/tests/ui_workspace_fixture.py)
