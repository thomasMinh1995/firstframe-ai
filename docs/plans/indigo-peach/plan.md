# Indigo & Peach · Giai đoạn 2

Ngày 14/12/2026, người dùng chọn **B · Indigo & Peach** sau khi thử bốn phương án. Dùng chàm đậm cho khung và điều hướng, đào cho thao tác hoặc điểm nhấn trên nền tối, giấy kem cho vùng viết. Giữ tên sáu bước, nghiệp vụ, dữ liệu và quyền của tác giả. Không merge nếu chưa có xác nhận.

Mốc audit `5227e9c`. Baseline triển khai `origin/dev` tại `315f9a51dc3b28e15627bc3b3460dacdb50f9e3a`, đã có [tối ưu Chất liệu mobile](../workspace-mobile-material-layout/plan.md). Mọi PR loại fix vào `dev`. Tổng thêm + xóa tính cả test và tài liệu ≤ 499 dòng mỗi PR. Cập nhật SHA trước khi tách nhánh phụ thuộc, chỉ sau khi đã xác nhận squash của các phần cần thiết.

## Phạm vi và thứ tự

| PR | Nhánh | Issue | Sau PR | Dự toán | Nghiệm thu |
|---|---|---|---|---|---|
| [1](pr-1-body.md) | `fix/indigo-workspace-foundation` | [#414](https://github.com/thomasMinh1995/firstframe-ai/issues/414) | Độc lập | 450 | Áp dụng Indigo & Peach cho nền, điều khiển và điều hướng FirstFrame. |
| [2](pr-2-body.md) | `fix/indigo-landing` | [#415](https://github.com/thomasMinh1995/firstframe-ai/issues/415) | Độc lập | 465 | Thiết kế lại landing Indigo & Peach với minh họa Vải đầu mùa. |
| [3](pr-3-body.md) | `fix/indigo-public-type` | [#416](https://github.com/thomasMinh1995/firstframe-ai/issues/416) | Độc lập | 240 | Tự phục vụ phông tiếng Việt cho landing và đăng nhập. |
| [4](pr-4-body.md) | `fix/indigo-project-navigation` | [#417](https://github.com/thomasMinh1995/firstframe-ai/issues/417) | 1 | 415 | Thu gọn điều hướng dự án và đưa Chất liệu lên trước theo phương án B. |
| [5](pr-5-body.md) | `fix/indigo-story-outline` | [#418](https://github.com/thomasMinh1995/firstframe-ai/issues/418) | 1, 4 | 450 | Phân cấp Làm rõ, Story plan và Dàn cảnh theo phương án B. |
| [6](pr-6-body.md) | `fix/indigo-writer` | [#419](https://github.com/thomasMinh1995/firstframe-ai/issues/419) | 1, 4 | 470 | Ưu tiên trang viết và góp ý có nguồn theo phương án B. |
| [7](pr-7-body.md) | `fix/indigo-library-reader` | [#420](https://github.com/thomasMinh1995/firstframe-ai/issues/420) | 1, 4 | 440 | Đồng bộ Bản đã lưu và Đọc & xuất trên nền giấy Indigo & Peach. |

PR 1 chuẩn hóa biến, header, điều hướng, điều khiển dùng chung, đăng nhập, tương phản thư viện và DESIGN.md. PR 2 dùng CSS cục bộ landing, hoạt động với font hệ thống. PR 3 cung cấp font độc lập trên landing và đăng nhập. Kiểm lại cả ba cùng nhau trong checkout QA trước khi đề nghị duyệt. Các phần 4–7 dùng hệ thống màu và bố cục đã tích hợp. Nếu vượt dự toán, tách tiếp và bổ sung mẫu PR.

## Nguồn, bố cục và trạng thái

- [Vải đầu mùa](../../../frontend/app/sampleProject.ts) dùng đoạn trưa cho LandingExample và đoạn sáng cho /sample. Giữ nguyên thứ tự, ngắt dòng và dấu. Tham chiếu [prototype](../../../frontend/app/prototype/page.tsx) cho bốn cảnh và các mốc. Dùng nhãn thật trong WorkspaceTools, AuthGate, SavedLibrary và ScreenplayReading.
- Dùng CSS hiện có, tham khảo [lưới](https://getbootstrap.com/docs/5.3/layout/grid/), [khoảng cách](https://getbootstrap.com/docs/5.3/utilities/spacing/) và [nút Bootstrap](https://getbootstrap.com/docs/5.3/components/buttons/). Không thêm framework. Dùng lại điều khiển và nhãn gốc, giảm khung lồng nhau. Không đổi API hoặc gọi model khi chỉ chuyển màn.
- Bảng B gồm khung #202342, sáng #FFF9EF, đào #FFBA95, giấy #FFFDF7, nền #F5F3EF, nền phụ #EEEDF6, mực #20233D, nhãn #575969, đường #DBD9D4, viền trường #777889, hành động #383E79, hover #252B60, focus #5253AC và lỗi #A33327. Dùng viền sáng hoặc đào trên chàm. Kiểm cả hover, nhấn, đã chọn, focus, disabled.
- Khi chưa có dự án cho tạo mới và xem mẫu. Giữ nhãn khi đăng nhập, hủy, popup bị chặn và thử lại. Đang xử lý thì báo bằng chữ và chặn gửi trùng. Lưu thành công có trạng thái, lỗi lưu giữ nội dung và cho thử lại. Tách câu trả lời, bản đang viết và nháp AI. Chỉ áp dụng sau lựa chọn rõ của tác giả.
- Giữ điều hướng phím, tiêu điểm khi đổi bước, xem nguồn và đóng hộp thoại. Khi chưa lưu hoặc thiếu nội dung, giữ cảnh báo, đường quay lại sửa và tải lại bản PDF đã chọn. Không gộp khôi phục với đọc đối chiếu.

## Kiểm thử

Chạy từ frontend trong checkout sạch theo package-lock, không nạp dotenv. Backend với PYTHON_DOTENV_DISABLED=1 và SQLite tạm của ui_workspace_fixture.py, Google qua SDK giả và API giả. Chụp ảnh trước/sau 320, 390, 768, 1440 px. Kiểm chữ dài, tràn, Tab, Shift+Tab, Enter, Escape, trạng thái và tương phản chữ thường ≥ 4,5:1, viền cần nhận biết và focus ≥ 3:1.

| PR | Ca hồi quy từ frontend | Đỏ → xanh dự kiến |
|---|---|---|
| 1 | `node tests/indigo-foundation.cjs` | Xanh cũ, thiếu vai trò viền và focus → đúng màu B, chữ, nút, nhãn ảnh và viền đạt ngưỡng. |
| 2 | `pnpm test · landing-indigo.cjs` | Thiếu khung chàm, minh họa và thao tác đọc → giữ đúng trích đoạn, điều hướng và bố cục B. |
| 3 | `node tests/authentication.browser.cjs · checkPublicTypography` | Thiếu font tự phục vụ → trình duyệt nạp đủ dấu, chữ nghiêng và giữ kiểu kịch bản. |
| 4 | `node tests/authentication.browser.cjs · projectNavigation` | Thừa tầng trước ô nhập → nhãn, thao tác dự án, dòng đầu và trạng thái lưu nhìn thấy. |
| 5 | `node tests/story-plan-checkpoint-focus.browser.cjs · outlineReadingOrder` | Mốc truyện khó theo dõi → thứ tự thẳng, công cụ truy cập được, focus đúng khi mở lại. |
| 6 | `node tests/screenplay-mobile.browser.cjs · writerFocus` | Thiếu bố cục tập trung → mở đúng cảnh, nội dung đang sửa không mất khi điều hướng và góp ý. |
| 7 | `node tests/saved-library.browser.cjs · readerHierarchy` | Phiên bản và nguồn tranh chỗ toàn văn → đọc, đối chiếu và tải đúng bản, trả focus. |

Với mọi PR, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và suite liên quan. Khi đụng Workspace kịch bản, chạy suite mobile 320/390 theo workflow. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` từ root, so với GitHub. Tự review từng diff và trò chuyện review, theo dõi Checks và Screenplay mobile đến khi đạt trên cùng head.

## Nhật ký triển khai

- #414 trên `315f9a5` · Kiểm màu thất bại ở #f6f3ec, `node tests/saved-library.browser.cjs` xác nhận nhãn #69766b trên #f6f7f2 chỉ đạt 4,43:1. Sau sửa, cả hai đạt, nhãn 6,24:1, viền ≥ 3,74:1, focus ≥ 5,66:1. Chrome 320/390/768/1440, Tab, Shift+Tab, Enter, Space, Escape qua thư viện, đổi bước và nhập Chất liệu dài từ Vải đầu mùa đều đạt. Suite mobile 48/48.
- [#421](https://github.com/thomasMinh1995/firstframe-ai/pull/421) · #415 · `845ab176ca217239c91384187048209e7f750aaf` · RED thiếu tranh và trích đoạn, GREEN 38 bộ. 291 dòng và WebP. Giữ #305e4b cho liên kết đọc trên giấy theo kiểm thử hiện có. CI 4/4 đạt.
- [#422](https://github.com/thomasMinh1995/firstframe-ai/pull/422) · #416 · `e9bf5b3ef47c6356e6f9683a23875c3889ed10aa` · RED Georgia thiếu phông Việt, GREEN 37 bộ và xác nhận glyph trong Chrome. 197 dòng gồm giấy phép. CI 4/4 đạt.

### Xác nhận squash vào dev ngày 14/12/2026

Chỉ ba PR dưới đây được người dùng cho phép squash. Đã đối chiếu diff, kiểm đủ bốn job trên mỗi head, xác nhận từng commit trong lịch sử dev.

| PR | SHA đã kiểm | SHA squash | Tổng dòng | CI |
|---|---|---|---|---|
| [#423](https://github.com/thomasMinh1995/firstframe-ai/pull/423) | `6e8ff453f0d52492707f045ca5e8a7e2ae2d344d` | `596cd32f104ff0ca7d3da5a2a150eede85235d5d` | 489 | 4/4 |
| [#421](https://github.com/thomasMinh1995/firstframe-ai/pull/421) | `845ab176ca217239c91384187048209e7f750aaf` | `3a9e598433ae29a490c5e1b03e9a487dd98a6151` | 291 | 4/4 |
| [#422](https://github.com/thomasMinh1995/firstframe-ai/pull/422) | `e9bf5b3ef47c6356e6f9683a23875c3889ed10aa` | `a65d11c786ab54e861a8f7ff7964b8451d717d22` | 197 | 4/4 |

### PR 4 · #417 · Chất liệu và điều hướng

- Nhánh `fix/indigo-project-navigation` từ `origin/dev` tại `a65d11c786ab54e861a8f7ff7964b8451d717d22`. Giữ dự toán 415 dòng và trần 499. Chờ xác nhận riêng trước khi merge. #418–#420 cần PR này đã squash.
- Thu gọn cách đổi dự án, giữ nơi lưu và lối mở hướng dẫn. Đưa ô Chất liệu và nút làm rõ lên trước các trường tùy chọn. Tách bộ chọn công cụ sang bên phải trên màn rộng và sau nội dung ở màn hẹp. Dùng lại sáu bước, nhãn lưu và thông báo thật, màu B, Be Vietnam Pro và Source Serif 4 sẵn có.
- Dự án trống cho tạo mới và mở mẫu. Với dự án mới, nút làm rõ bị khóa tới khi có nội dung. Đã phân tích thì giữ lối sang Làm rõ. Khi sửa vẫn báo thay đổi nguồn, giữ nháp, thông báo đang lưu, đã lưu, lỗi và Thử lưu lại. Không đổi cách lưu, gọi AI hay tiếp tục lượt đang có.
- RED → GREEN bằng `node tests/authentication.browser.cjs` với Google giả lập. Đo vị trí nút làm rõ trên dự án mới, xác nhận một hành động chính sát ô nhập, trước giới hạn và bộ chọn. Kiểm bàn phím, tên dài, dấu và nhiều dòng từ sampleIdea trong Vải đầu mùa, mở lại dự án và các ca #413. Giữ nguyên toàn bộ kỳ vọng cũ.

#### Kết quả kiểm #417 trước khi mở PR

- Trên `a65d11c`, ở 320/390/768/1440 × 900 với tài khoản Google giả lập tên dài, mép trên nút ở 1115/1035/1129/1097 px. Cùng ca sau sửa lần lượt là 681/628/597/605 px. Nút cao 46 px và chỉ có một nút làm rõ. Hết chồng nhãn Đổi bước. `node tests/mobile-workspace-project-context.browser.cjs` từ lỗi bộ chọn vẫn mở sang đạt ở 320/390/1440, kể cả focus sau khi đổi.
- Đối chiếu 32 cặp ảnh với dev và bốn ảnh Chất liệu mẫu B, giữ sáu bước và tiêu đề dự án thật. Không tràn ngang. Văn bản trên giấy 15,08:1, nút chính 9,84:1, focus trên giấy 6,47:1 và trên chàm 9,21:1. Tab, Shift+Tab, Enter, Space và Escape qua thư viện, đổi bước, nhập và lưu giữ nguyên tiếng Việt nhiều dòng. Lỗi lưu giả lập 503 cho thử lại mà vẫn giữ bản sửa.
- Cổng frontend đạt 39 bộ, Chrome đạt đăng nhập, Chất liệu mới và đã lưu, hướng dẫn bảy bước, trở lại đúng cảnh, đổi dự án thất bại và 48/48 ca mobile. [Staging dev](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49219657457) đạt sau ba squash.
- Bài bổ sung `author-led-workflow.browser.cjs:51` dừng ở cả dev và nhánh này vì truy vấn cùng lúc ba nút trong Story plan. Giữ nguyên bài cũ. Kiểm riêng theo giao diện hiện tại đạt từ Chất liệu tới xuất PDF, đổi nguồn, tải lại, thực hành Chất liệu và mở lượt tự động cũ.

### Mốc Giai đoạn 2 sau điều hướng · 14/12/2026

[#424](https://github.com/thomasMinh1995/firstframe-ai/pull/424) cho #417 đạt 4/4 trên `bb98d162da5b65a71693e74d92faf62223520a82`, đã review 379 dòng và squash theo xác nhận. Commit `80212a0eadf4aebedfabd0330a11044bfcb63580` trên `origin/dev` có cùng cây với head. Đây là baseline mới cho ba nhánh fix 5–7 trong bảng trên. Bắt đầu #418 trước. #419 và #420 độc lập sau #424, mỗi phần có nhật ký riêng trong thư mục plan này. Chỉ mở PR nháp vào dev và chờ xác nhận mới trước khi merge.

### PR 5 · #418 · Làm rõ, Story plan, Dàn cảnh

- `fix/indigo-story-outline` vào `dev`, dự toán 450 dòng. Giữ màu B, phân cấp bằng khoảng trắng, kiểu chữ, đường ngăn và số mốc. Dùng các component có sẵn. Đối chiếu lời nhắc, câu hỏi, thứ tự mốc và bốn cảnh Vải đầu mùa từ sampleProject.ts và prototype/page.tsx.
- Đưa nội dung bước hiện tại lên trước công cụ phụ. Tách gợi ý khỏi câu trả lời đã quyết và câu còn mở. Giữ thao tác khi không có câu hỏi, đang xử lý, lỗi và thử lại. Khi đọc sớm, phân biệt đề xuất với bản đang viết và tiến trình. Giữ lối đóng, chọn nhận, sửa, hủy và focus. Dàn cảnh trống cho chọn nguồn, có cảnh thì đọc, thêm, đổi, hoàn tác và xem nguồn đúng bản.
- Trước/sau chạy `node tests/story-plan-checkpoint-focus.browser.cjs` với ca outlineReadingOrder trên SQLite tạm. Đo thứ tự, chỗ dành cho nội dung, cách trình bày mốc và danh sách cảnh. Kiểm phụ trợ về Làm rõ, dàn cảnh, chọn nhận, bàn phím, tên dài, màu và tràn ở 320/390/768/1440. Giữ các kỳ vọng đã có.

#### Kết quả trước khi mở PR 5

- Trên `80212a0`, outlineReadingOrder đỏ ở 1440 px với nhãn 13 px và hai danh sách xuống dòng theo đường gấp khúc. Sau sửa cùng ca đạt đủ bốn chiều rộng, nhãn 16 px, thứ tự đọc trùng thứ tự bàn phím. Đã bắt và sửa lỗi màu nhãn Mạch truyện 2,20:1 trong vòng thử. Nhãn và số mốc trên chàm lần lượt 14,52:1 và 9,21:1.
- 28 cặp ảnh thật của giao diện QA với dữ liệu Vải đầu mùa, không tràn. Tab, Shift+Tab, Space, Enter, Escape qua Làm rõ, sửa và hủy mốc, mở và đóng cảnh đều trả đúng focus, giữ chữ và không phát sinh lệnh ghi hay gọi AI khi chỉ điều hướng. Kiểm riêng trạng thái chờ, chọn nhận bản đầu, lỗi ngôn ngữ, tiến trình lỗi và hoàn tác cảnh.
- 39 bộ frontend và 48/48 ca mobile đạt. Trên dev sau squash, [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49222346755) và [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49222346676) đạt. [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49222346684) qua Compose, deploy thiếu dung lượng khi giải nén trước khi đổi bản. HTTPS hiện có trả 200, 200, 401 cho /health, / và /api/auth/me khi không đăng nhập. Cần khôi phục dung lượng máy chủ riêng.
