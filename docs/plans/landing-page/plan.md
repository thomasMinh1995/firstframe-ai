# Landing page FirstFrame

Khách mở `/` có thể hiểu FirstFrame giúp họ viết gì, đọc ví dụ Vải đầu mùa và vào `/workspace`. [Yêu cầu chi tiết](https://chatgpt.com/s/cx_6b1acbb9fa0c81919289d45d5a5bb262).

Base bắt đầu `origin/dev` tại `0ae37b8f58b6b313c85deab87a2d04a9d8755414`. Từng PR vào `dev`, tối đa 499 dòng thêm + xóa. Xác nhận SHA mới trước khi tạo nhánh phụ thuộc. Squash sau khi review và mọi check áp dụng xanh đúng head.

| PR và issue | Nhánh | Phụ thuộc | Dự toán thêm + xóa | Ca kiểm đỏ → xanh |
| --- | --- | --- | ---: | --- |
| 1 · #305 | `feat/landing-layout-copy` | Độc lập | 230 | Markup tĩnh thiếu bố cục → một H1, hai CTA chính, neo ví dụ và các phần đúng thứ tự. |
| 2 · #306 | `feat/landing-vai-dau-mua-example` | Độc lập | 105 | Thiếu nội dung mẫu cho landing → đọc đủ nội dung bốn mốc và kịch bản giữ cấu trúc. |
| 3 · #307 | `feat/landing-color-palette` | PR 1 và 2 đã squash | 150 | Bố cục thiếu màu yêu cầu → kiểm CSS/contrast, focus và đối chiếu workspace. |
| 4 · #308 | `feat/landing-workspace-routing` | PR 1–3 đã squash | 350 | Browser chưa thấy landing ở / hoặc đích riêng → khách và tài khoản Google giả lập đi đúng đường dẫn, kiểm link cũ và phân quyền. |
| 5 · #309 | `test/landing-browser-acceptance` | PR 1–4 đã squash | 220 | Bản tích hợp đạt tiêu chí thì ghi kết quả thật. Ca lỗi mới cần test đỏ rồi xanh nếu sửa. |

## Phạm vi và nghiệm thu

1. Bố cục một trang tiếng Việt theo thứ tự Mở đầu → Vải đầu mùa → Kịch bản mẫu → Bắt đầu viết. Dùng tiêu đề đã chốt, có trích đoạn ở đầu, hai nút Bắt đầu viết và neo Xem một ví dụ. Mobile đọc theo một cột. PR 1 cung cấp bố cục để PR 4 mở tại /.
2. Dùng demo README và dự án mẫu Vải đầu mùa. Khách đọc được khoảnh khắc, câu hỏi, thoại trước/sau có nhãn và cảnh đã lưu bằng văn bản, giữ dấu và xuống dòng. PR 2 cung cấp nội dung để PR 4 gắn vào trang.
3. CSS giới hạn trong landing. Nền than ở mở đầu, #fffefa cho kịch bản, #305e4b cho nút chính, thân bài ≥ 4,5:1. Phân biệt hai nút và thấy viền focus. Đối chiếu Viết và sửa cảnh, Đọc & xuất PDF.
4. Landing công khai ở /. Hai CTA vào /workspace, dùng xác thực Google hiện có, đăng nhập xong và tải lại giữ đúng trạng thái. Giữ đường quay lại từ Bản đã lưu, URL /?project=… và phân quyền dự án, /demo, /datasets.
5. Kiểm bản tích hợp ở 320 px, 390 px và desktop. Dùng chuột, chạm và bàn phím để kiểm thứ tự Tab, focus và Enter. Kiểm điều hướng, hai trạng thái đăng nhập, URL cũ, Bản đã lưu → Đọc kịch bản → Tải PDF. Ghi kết quả theo từng ca và cách tái hiện lỗi.

## Kiểm thử và theo dõi

- Checkout sạch, loại trừ tệp dotenv tự nạp, `PYTHON_DOTENV_DISABLED=1`. Khi dùng API lưu trữ, fixture tạo SQLite riêng trong thư mục tạm.
- Cài theo package-lock bằng `npm ci`. Cổng frontend `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chạy browser suite liên quan và kiểm toàn diff bằng `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
- Khi chờ CI ghi URL và SHA head vào bảng, tiếp tục PR độc lập nếu đủ điều kiện. Kiểm lại PR đang chờ trước khi mở PR khác, khi chuyển task và khi bàn giao.

| PR | Trạng thái | URL | SHA đã kiểm | CI | SHA squash |
| --- | --- | --- | --- | --- | --- |
| 1 | Chuẩn bị đỏ → xanh | | | | |
| 2 | Chuẩn bị đỏ → xanh | | | | |
| 3 | Chờ PR 1, 2 | | | | |
| 4 | Chờ PR 1–3 | | | | |
| 5 | Chờ PR 1–4 | | | | |
