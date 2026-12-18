# Giai đoạn 1 · Giao diện Việt và Anh

[Quay về kế hoạch](plan.md) · Loại chính `feat` · base `dev` · nền `e4187829c2fea9c6d5f6162dd32c66195cb7ef18`.

**Hoàn thành khi** tác giả dùng được cả hành trình ở một trong hai giao diện với cùng dữ liệu và cùng quyền. Các nhãn, lỗi và hướng dẫn đổi tại chỗ, kể cả nếu ngôn ngữ sáng tác được đặt ngược lại.

## Các quyết định triển khai

- Dùng lại [thiết kế Firstframe](../../../DESIGN.md), [đầu trang](../../../frontend/app/projectNavigation.css), [bố cục Workspace](../../../frontend/app/storyWorkspace.css) và [biến màu](../../../frontend/app/globals.css). Đặt bộ chọn gọn trên thanh chàm, cạnh trợ lý nhưng ngoài vùng đang bị khoá khi gọi AI. Trên màn hình hẹp, giữ nhãn truy cập đầy đủ và hai lựa chọn **Tiếng Việt** và **English**. Tránh cờ quốc gia. Không thêm hộp thoại giữa lúc viết.
- Đề xuất dùng `NEXT_PUBLIC_ENABLE_UI_LANGUAGE` khi tạo bản dựng. Truyền giá trị qua [Compose](../../../compose.staging.yaml) tới [Dockerfile](../../../deploy/staging/frontend.Dockerfile) trước `npm run build`. Thay đổi cờ cần dựng lại frontend. Khi tắt, giao diện dùng VI, giữ cookie để bật lại sau. Khi bật, thêm bộ chọn ở cả tuyến chưa đăng nhập và đã đăng nhập. Dùng một bộ chọn mỗi màn, dùng được trước khi có dự án. Kiểm cả hai bản dựng. Tại staging bật trước, chỉ bật rộng sau G1.
- `layout.tsx` khởi tạo, provider giữ tiếng hiện tại. Trang chủ và mẫu tĩnh dùng thành phần có thể nhận thay đổi ở client, giữ HTML ban đầu nhất quán. Không đưa nội dung dự án vào cookie. Xác minh hai yêu cầu song song, bộ nhớ đệm của máy chủ và reverse proxy không chia sẻ HTML sai ngôn ngữ. Nếu metadata cập nhật phía client, kiểm lần điều hướng sau không ghi đè tiếng đã chọn.
- Phân nhóm khoá theo tính năng như `workspace.save.pending` hoặc `outline.remove.confirm`. Hàm định dạng nhận tham số có kiểu. Không nối các mảnh câu dịch rời rạc. CI so khoá, đối số, HTML, `aria-label`, tiêu đề, alt, placeholder, tooltip và vùng thông báo. Chỉ cho phép ngoại lệ có mô tả cụ thể với dữ liệu tác giả, tên riêng, thuật ngữ, mẫu và nội dung được ghi lại. Thiếu khoá trong lúc chạy dùng bản Việt an toàn, CI phải báo lỗi.
- Giữ thông điệp trong state bằng mã và tham số, kể cả notice, busy, saveError, lỗi ảnh, dự thảo, stream và cảnh báo chưa lưu. Ví dụ `{code: "response_language_required"}` cùng trỏ tới `#response-language` ở hai UI. HTTP giữ trường `detail` và thêm `code` cùng `params` ở ngoài. Với lỗi có sẵn `detail.code` giữ cả cách đọc cũ. NDJSON thêm mã trên sự kiện lỗi. Trả số cảnh, giới hạn và giây chờ khi cần. Không thêm tài liệu dự án hay khoá bí mật vào lỗi.
- Tách nhãn nguồn do hệ thống đặt khỏi chữ thật của tác giả. Giữ `id`, `field`, `category`, lời trích và nội dung xác minh ở backend. Ánh xạ nhãn hiển thị từ các trường cấu trúc. Khi không xác định được nhãn cũ, hiển thị nguồn lịch sử nguyên văn cùng nhãn giải thích ngắn.
- [Mẫu tĩnh](../../../frontend/app/sampleProject.ts) có hai cảnh minh hoạ khác nhau. Giữ cảnh mở đầu buổi sáng của `/sample` và câu “Ngồi xuống ăn với mẹ đi.” của trang chủ. Dùng bản Anh trong [README](../../../README.md) làm chuẩn cho phần tương ứng. Mẫu được biên tập trước, không gọi AI dịch khi chuyển ngôn ngữ.
- Giữ tiếng sáng tác trong dữ liệu hiện tại. Kết thúc giai đoạn 1, người viết có thể đổi giao diện trong lúc AI đang chạy mà vẫn giữ nguyên ngôn ngữ đã chọn cho lượt đó. Với dàn cảnh cũ vẫn dùng tiếng của nguồn cho tới PR 31. Trước PR 33, chỉ mô tả phạm vi đã triển khai, không hứa mọi lần viết tiếp đều dùng lựa chọn mới.

## Danh sách bàn giao

Mở từng số để xem mẫu PR, tệp chính, ca kiểm trước khi sửa và kỳ vọng sau sửa. Cột **Sau** dẫn tới số thứ tự công việc trong kế hoạch. GitHub sẽ cấp số PR thực tế khi mở. Mỗi dòng có base `dev` và một issue dự kiến cùng tên, sẽ điền số khi triển khai. Tổng là dòng thêm cộng dòng xoá, tối đa 499.

| PR | Phạm vi issue | Nhánh → dev | Sau | Tổng dự kiến |
| --- | --- | --- | --- | ---: |
| [01](pr-1-body.md) | Chốt cách tách hai ngôn ngữ | `docs/bilingual-workflow` | — | 498 |
| [02](pr-2-body.md) | Cấp ngôn ngữ giao diện từ đầu trang | `feat/ui-language-provider` | 01 | 405 |
| [03](pr-3-body.md) | Trả mã lỗi ổn định qua HTTP và stream | `feat/localizable-api-errors` | 02 | 410 |
| [04](pr-4-body.md) | Giữ đúng trạng thái tự lưu khi đổi tiếng | `fix/locale-safe-project-save` | 02, 03 | 440 |
| [05](pr-5-body.md) | Tách tiến trình khỏi tiếng sáng tác | `fix/ui-language-progress` | 02–04 | 385 |
| [06](pr-6-body.md) | Trang chủ và dự án mẫu Việt – Anh | `feat/bilingual-landing-sample` | 02 | 430 |
| [07](pr-7-body.md) | Đăng nhập và khôi phục phiên | `feat/bilingual-account` | 02–04 | 345 |
| [08](pr-8-body.md) | Điều hướng và quản lý dự án | `feat/bilingual-workspace-navigation` | 02, 04, 05, 07 | 465 |
| [09](pr-9-body.md) | Đặt hai lựa chọn đúng chỗ trong Chất liệu | `feat/writing-language-control` | 04, 05, 08 | 420 |
| [10](pr-10-body.md) | Tour bảy bước theo tiếng giao diện | `feat/bilingual-onboarding` | 08, 09 | 365 |
| [11](pr-11-body.md) | Trợ lý theo ngữ cảnh và hướng dẫn nhanh | `feat/bilingual-contextual-guide` | 08–10 | 390 |
| [12](pr-12-body.md) | Khung truyện, lưu tạm và nhận bản | `feat/bilingual-story-plan` | 05, 08, 09 | 435 |
| [13](pr-13-body.md) | Đọc góp ý có nguồn ở hai giao diện | `feat/bilingual-story-feedback` | 12 | 420 |
| [14](pr-14-body.md) | Lập và sửa dàn cảnh | `feat/bilingual-scene-outline` | 08, 12 | 465 |
| [15](pr-15-body.md) | Gợi ý và góp ý dàn cảnh | `feat/bilingual-scene-ideas` | 14 | 415 |
| [16](pr-16-body.md) | Trình viết và sửa kịch bản | `feat/bilingual-screenplay-editor` | 08, 14 | 465 |
| [17](pr-17-body.md) | Xem trước và nhận phương án sửa | `feat/bilingual-screenplay-proposals` | 16 | 390 |
| [18](pr-18-body.md) | Góp ý cảnh và quay về nguồn | `feat/bilingual-screenplay-sources` | 13, 16, 17 | 455 |
| [19](pr-19-body.md) | Phác hình và cảnh báo ảnh | `feat/bilingual-sketch-panels` | 15, 16 | 350 |
| [20](pr-20-body.md) | Trạng thái tạo nháp và khôi phục | `feat/bilingual-draft-status` | 03–05, 08 | 455 |
| [21](pr-21-body.md) | Đọc và sửa bản nháp tự động | `feat/bilingual-draft-reader` | 16, 18, 20 | 445 |
| [22](pr-22-body.md) | Bản đã lưu và lịch sử | `feat/bilingual-saved-library` | 12, 14, 16, 18 | 425 |
| [23](pr-23-body.md) | Trình đọc và tải bản đã chọn | `feat/bilingual-screenplay-export` | 19, 22 | 405 |
| [24](pr-24-body.md) | Công cụ, demo và prototype | `feat/bilingual-tools-demo` | 07, 13, 23 | 460 |
| [25](pr-25-body.md) | Danh sách và trao đổi dataset | `feat/bilingual-dataset-transfer` | 03, 07, 24 | 450 |
| [26](pr-26-body.md) | Đối chiếu và hiệu chỉnh dataset | `feat/bilingual-dataset-review` | 25 | 405 |
| [27](pr-27-body.md) | Kiểm đủ giao diện và mở bộ chọn | `feat/release-ui-language` | 02–26 | 440 |

## Cách chạy ca kiểm

Áp dụng [quy trình chung](plan.md) cho cả hai giai đoạn. Thêm ca cụ thể vào đúng bộ trước khi chạy. Tệp ghi “mới” chưa có trên SHA nền. Trong các mẫu dùng các ký hiệu sau để gắn lệnh với từng tệp.

| Ký hiệu | Lệnh và điều kiện |
| --- | --- |
| F | Trong `frontend/` chạy `pnpm test`, xác minh bộ `tests/<tên>.cjs` trong mẫu thực sự chạy qua [script](../../../frontend/scripts/test.cjs). Bổ sung đầu vào biên dịch nếu chưa có. |
| B | Trong `frontend/` chạy `node tests/<tên>.browser.cjs` cho từng tệp với Playwright, Chrome, app và API giả hoặc tạm theo chính fixture của tệp. `process-timeline.browser.cjs` cần thêm đối số thư mục chứa `OperationProgress.js` đã biên dịch. |
| P | Trong `backend/` chạy `python -m pytest -q tests/<tệp>.py` cho từng tệp nêu ở mẫu hoặc truyền các đường dẫn cùng lệnh. |
| M | Chạy `pnpm test:browser:screenplay-mobile` với fixture và cấu hình của workflow mobile, kiểm cả 320 và 390 px. |

## G1 · Nghiệm thu trước khi bật rộng

1. Thử từng giao diện với cả `auto`, `vi` và `en`. So sánh cùng phiên bản trước và sau VI → EN → VI. Không thay URL, revision, nội dung, dấu xuống dòng, thời lượng, số lần gọi AI hay số lần ghi dự án. Khi đang lưu sẵn, cho phép duy nhất lượt đã lên lịch theo thay đổi của tác giả. So với phiên đối chứng không đổi UI.
2. Đi từ trang chủ qua đăng nhập, dự án mới, sáu bước, xem trước, nhận, đọc, PDF, thư viện, tour và trợ lý. Kiểm từng loại trống, đang chạy, đã lưu, có sửa, thất bại, chưa rõ kết quả, không có quyền và mất phiên. Đổi tiếng sau checkpoint, khi ảnh đang chờ, giữa bước nháp, trong bản xem trước và sau lỗi. Chỉ nhãn đổi, thao tác đang chạy không khởi động lại.
3. Kiểm toàn bộ route `/`, `/workspace`, `/library`, `/sample`, `/tools`, `/demo`, `/datasets`, `/prototype` cùng trạng thái đăng nhập Google giả lập và local. Không còn chuỗi giao diện sai tiếng ngoài ngoại lệ đã duyệt. Không yêu cầu dịch giao diện do trình duyệt hoặc Google cung cấp.
4. Ở 320, 390, 1440 px, không tràn ngang, mất nút hay che trường. Dùng Tab, Shift+Tab, Enter, Space, Escape. Kiểm focus thấy rõ, quay lại đúng nơi mở, không mất chọn chữ, tương phản chữ thường tối thiểu 4,5 trên 1, viền điều khiển và focus 3 trên 1. Chuyển ngôn ngữ cập nhật `lang`, thông báo một lần, không đọc lại cả bản thảo. Không gắn ngôn ngữ của giao diện cho trích dẫn đã biết khác tiếng.
5. Trình duyệt mới mặc định VI. Đặt EN, tải lại, mở thẻ mẫu, đổi dự án và đăng nhập lại vẫn EN. Cookie sai, hết hạn, bị chặn và hai phiên đồng thời phải tuân theo quy tắc khởi tạo. Kiểm không có lỗi hydration và bộ nhớ đệm không trả nhầm ngôn ngữ giữa hai người dùng.
6. Ghi SHA, cấu hình, ảnh hoặc log từng trạng thái, so request và snapshot đã loại dữ liệu riêng. Mọi ca bắt buộc phải đạt, không còn thiếu khoá, lỗi dữ liệu, nhận sai bản hoặc AI tự chạy. Nếu trượt, giữ bộ chọn ở môi trường thử. Chất lượng nội dung AI được đánh giá riêng ở G2.
