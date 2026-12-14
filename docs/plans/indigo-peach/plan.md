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
- [#421](https://github.com/thomasMinh1995/firstframe-ai/pull/421) · #415 · `845ab176ca217239c91384187048209e7f750aaf` · RED thiếu tranh và trích đoạn, GREEN 38 bộ. 291 dòng và WebP. Giữ #305e4b cho liên kết đọc trên giấy theo kiểm thử hiện có. CI đang chạy lúc lập bản ghi.
- [#422](https://github.com/thomasMinh1995/firstframe-ai/pull/422) · #416 · `e9bf5b3ef47c6356e6f9683a23875c3889ed10aa` · RED Georgia thiếu phông Việt, GREEN 37 bộ và xác nhận glyph trong Chrome. 197 dòng gồm giấy phép. CI đang chạy lúc lập bản ghi.
