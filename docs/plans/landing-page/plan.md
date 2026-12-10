# Landing page FirstFrame

Khách mở `/` có thể hiểu FirstFrame giúp họ viết gì, đọc ví dụ Vải đầu mùa và vào `/workspace`. [Yêu cầu chi tiết](https://chatgpt.com/s/cx_6b1acbb9fa0c81919289d45d5a5bb262).

Base bắt đầu `origin/dev` tại `0ae37b8f58b6b313c85deab87a2d04a9d8755414`. Từng PR vào `dev`, tối đa 499 dòng thêm + xóa. Xác nhận SHA mới trước khi tạo nhánh phụ thuộc. Squash sau khi review và mọi check áp dụng xanh đúng head.

| PR và issue | Nhánh | Phụ thuộc | Dự toán thêm + xóa | Ca kiểm đỏ → xanh |
| --- | --- | --- | ---: | --- |
| 1 · #305 | `feat/landing-layout-copy` | Độc lập | 230 | Markup tĩnh thiếu bố cục → một H1, hai CTA chính, neo ví dụ và các phần đúng thứ tự. |
| 2 · #306 | `feat/landing-vai-dau-mua-example` | Độc lập | 105 | Thiếu nội dung mẫu cho landing → đọc đủ nội dung bốn mốc và kịch bản giữ cấu trúc. |
| 3 · #307 | `feat/landing-color-palette` | PR 1 và 2 đã squash | 150 | Bố cục thiếu màu yêu cầu → kiểm CSS/contrast, focus và đối chiếu workspace. |
| 4 · #308 | `feat/landing-workspace-routing` | PR 1 và 2 đã squash. Squash PR 3 trước khi mở landing tại / | 350 | Browser chưa thấy landing ở / hoặc đích riêng → khách và tài khoản Google giả lập đi đúng đường dẫn, kiểm link cũ và phân quyền. |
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
| 1 | Đã squash | [#311](https://github.com/thomasMinh1995/firstframe-ai/pull/311) | `b86a9b9db334f89a182398fd17730481c46b9635` | 4/4 xanh | `e460c3c0b13200d20014989b8d5fcb6f002c9827` |
| 2 | Đã squash | [#312](https://github.com/thomasMinh1995/firstframe-ai/pull/312) | `334f913b30f55de4da61e296517f663d34e10b3d` | 4/4 xanh | `ac26b35a0047f6a1a97861670378c9c44747924c` |
| 3 | Đã squash | [#314](https://github.com/thomasMinh1995/firstframe-ai/pull/314) | `a677a60ab0c760a150e7f50bbea88cc47462bff0` | 4/4 xanh | `f3040ebedc4dfbbd262505db4e32d46a85b91b91` |
| 4 | Đã squash | [#316](https://github.com/thomasMinh1995/firstframe-ai/pull/316) | `a2ad0962062f7a76b92c5bc26f102bd2f439f799` | 4/4 xanh | `abbf11b890e303851dc409af9a2f499ff2db1785` |
| 5 | Nghiệm thu đạt | [Issue #309](https://github.com/thomasMinh1995/firstframe-ai/issues/309) | `abbf11b890e303851dc409af9a2f499ff2db1785` | 4/4 trên head tích hợp #316 | |

### Kiểm bổ sung

- PR 1–2 ghi RED tại `0ae37b8` do thiếu bố cục và dữ liệu mẫu. Cùng ca kiểm GREEN trên mỗi head của PR. GIF có cảnh buổi trưa và không cần hỏi thêm, nên câu hỏi landing được ghi là minh họa.
- PR 3 ghi RED tại `ac26b35` do thiếu màu giấy. Chrome tại 320, 390 và 1440 px cho thân bài tối thiểu 13,06:1, CTA chính 7,36:1 và viền focus 3 px. Màu hai màn workspace đối chiếu trùng baseline.
- PR 4 chạy `node tests/authentication.browser.cjs` RED tại `ac26b35` vì khách vào / chưa thấy H1 landing. Ca kiểm GREEN trên head định tuyến với Google giả lập, gồm tải lại, URL cũ, liên kết Bản đã lưu và giới hạn quyền. Backend `tests/test_authentication.py` 22/22.
- Ca bổ sung `workspace-ui.browser.cjs:25` thất bại ở assert `:modal` của popup góp ý card trên cả baseline `0ae37b8` lẫn build định tuyến trước khi tới bước đổi URL. Ca này nằm ngoài các check CI và phạm vi chỉnh sửa landing.

## Nghiệm thu bản tích hợp

Kiểm Chrome headless trên `dev` tại `abbf11b890e303851dc409af9a2f499ff2db1785`, với hai cấu hình build từ cùng SHA. Bản local dùng API và SQLite fixture tạm để lưu và xuất PDF. Bản Google dùng SDK và tài khoản giả lập của suite xác thực.

| Kịch bản | 320 × 900 | 390 × 900 | 1440 × 900 |
| --- | --- | --- | --- |
| Mở /, đọc đủ ví dụ và bản kịch, thứ tự một cột trên mobile và hai cột phần mở đầu trên desktop, không tràn ngang | Đạt | Đạt | Đạt |
| Kích hoạt Xem một ví dụ và Bắt đầu viết bằng thao tác chạm hoặc chuột | Chạm đạt | Chạm đạt | Chuột đạt |
| Tab qua hai CTA đầu trang, viền focus 3 px, Enter đến ví dụ rồi CTA cuối vào /workspace | Đạt | Đạt | Đạt |
| Chưa đăng nhập và đã đăng nhập dùng cả hai CTA, tải lại workspace giữ phiên, quyền dự án và trang quản trị | Google giả lập đạt | Google giả lập đạt | Google giả lập đạt |
| URL cũ giữ mã dự án, query và fragment. Mở Bản đã lưu, quay lại workspace, đọc đúng kịch bản và tải tệp PDF | Đạt | Đạt | Đạt |
| Màu đo được trên Viết và sửa cảnh, Đọc & xuất PDF khớp baseline | Đạt | Đạt | Đạt |

Cùng bộ mã nguồn với head `a2ad096` đã qua 37 suite frontend, 46/46 ca kịch bản mobile, suite Bản đã lưu và onboarding. Backend auth 22/22. Các ca PDF ở bảng trên tải được tệp có chữ ký `%PDF-` từ fixture thực. OAuth Google với tài khoản thật chưa nằm trong lượt kiểm này.

Ca PDF ban đầu dùng cảnh chưa có khối nội dung nên nút xuất bị khóa đúng thiết kế. Ca nghiệm thu chờ dự án tải xong, điền hành động và lời thoại trong SQLite thử, rồi tải thành công ở cả ba viewport. Ca popup góp ý card tùy chọn nêu ở trên vẫn tái hiện bằng cách chạy `node tests/workspace-ui.browser.cjs` và mở góp ý card số 3.
