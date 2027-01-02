# Tour người dùng mới: kiểm chứng và review

## Kiểm tra đường viết tay trên bản tích hợp P0

Bắt đầu bằng tài khoản thử có thư viện trống. Chọn **Dự án mới** và bỏ qua tour. Đừng mở Làm rõ. Thử lần lượt hai đường trong [hướng dẫn](../../README.md#tự-viết-trên-bản-tích-hợp-p0). Dừng ở trạng thái đã lưu rồi tải lại trang. Xác minh diễn tiến, tiêu đề, dấu tiếng Việt và người nói sau khi mở lại.

Từ **Đọc & xuất**, chọn bản đã đọc và tải PDF. Sửa một câu thoại, lưu, chọn bản B rồi mở lại PDF A từ lịch sử. So sánh nội dung hai bản. Khi gặp cảnh báo về số cảnh, kiểm tra số cảnh thực có trước khi quyết định viết tiếp hoặc xuất sớm.

## Lịch sử

Triển khai theo [issue #22](https://github.com/thomasMinh1995/firstframe-ai/issues/22)
và [plan đã review](../plans/new-user-tour.md), từ `dev` sau merge PR #23.

## Tour hiện tại

1. **Dự án mới**
2. **Chất liệu**
3. **Làm rõ**
4. **Story plan**
5. **Dàn cảnh**
6. **Viết & sửa**
7. **Lưu**

**Hướng dẫn sử dụng** và **Bắt đầu hướng dẫn** mở Trợ lý FirstFrame.
Trợ lý giải thích bước hiện tại, trả lời câu hỏi nhanh và chỉ vào đúng
điều khiển. Người viết tự quyết định khi nào tạo, lưu, nhận đề xuất hay xuất.
Chọn **Xem tour 7 bước** để bắt đầu lại hoặc **Tiếp tục hướng dẫn** khi
có tiến độ phù hợp. Nếu chưa có cảnh để viết, **Thực hành** ở bước 6 đưa
về trợ lý để tìm phần còn thiếu và vẫn giữ bước 6.

Ở các bước khác, **Thực hành** đóng thẻ và
chuyển focus tới vùng làm việc. Ở bước **Làm rõ**, để trống câu hỏi nào bạn
muốn AI đề xuất. Khi sẵn sàng, dùng **Tạo khung truyện** cho dự án mới hoặc
**Tạo đề xuất khung truyện** nếu đã có Story plan. Tour chỉ chuyển bước khi
bạn bấm **Tiếp** hoặc **Tiếp tục hướng dẫn**. Chỉ thao tác trên nút của
workspace mới gửi yêu cầu tạo nội dung.

Bước **Story plan** đưa bạn đến đề xuất đầu tiên để đọc. Khi muốn dùng đề
xuất làm bản đang viết, chọn **Dùng khung này** rồi tiếp tục sang **Dàn cảnh**.

Bước **Viết & sửa** chỉ sang **Đọc & xuất** để tải PDF. Tiến độ tour lưu
theo trình duyệt. Phiên bản v4 đọc được tiến độ v2 và v3. Xem [hợp đồng
tour 7 bước](release-r2b-onboarding-2026-11-24.md) để biết phạm vi CI.

### Kiểm tra khi đang viết

- Mở trợ giúp từ một cảnh, xem tới Làm rõ, rồi đóng. Kiểm tra màn, vị trí cuộn, vùng chọn và bộ chọn dự án. Tải lại cùng thẻ phải về màn gốc.
- Ở bước 5, thử khi chưa có nguồn, danh sách trống, cảnh thiếu diễn tiến và dàn cảnh đủ để lưu. Ở bước 6, khi đã đủ cảnh, Thực hành mở phần đối chiếu. Người viết tự bấm nút bắt đầu viết.
- Khi đang Tập trung, Escape lần đầu chỉ thoát chế độ này. Kiểm tra vùng sáng và thanh lưu ở 320 × 568 trước khi bấm Thực hành.

### Tour mẫu Vải đầu mùa

Từ lời mời ban đầu, trợ lý hoặc `/sample`, mở **Thử Vải đầu mùa · Từ ý tưởng đến PDF**.
Thử cả hai câu kết, tải lại bản đầu sau khi đọc bản sửa. Đối chiếu tệp với toàn văn,
kiểm tra thẻ gốc và thử lại khi tải lỗi. Phiên mẫu dùng `firstframe:sample-tour:v1`
trong sessionStorage. **Bắt đầu lại** chỉ xóa lựa chọn của phiên mẫu.

Dùng checkout QA riêng không có `.env`, Node 24+, Chrome, Playwright và
các gói trong `backend/requirements-dev.txt`. Trong `frontend/`, dùng cùng
`TOUR_TEST_URL` và bản dựng như tác vụ browser của CI.

```sh
node tests/tour-writing.browser.cjs
node tests/sample-tour.browser.cjs
# Chạy trên bản dựng có NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true
node tests/sample-tour.browser.cjs --languages
```

Khi sửa nội dung mẫu, cập nhật phiên bản tên tệp trong bộ sinh và kiểm thử.
Từ `backend/`, sinh lại hai PDF cùng `frontend/app/sample/tour/files.json`.
Đưa cả ba tệp vào cùng bản dựng rồi chạy lại kiểm tra tải xuống.

```sh
PYTHON_DOTENV_DISABLED=1 python scripts/generate_sample_tour.py
PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_screenplay_pdf.py tests/test_sample_tour_pdf.py
```

## Kết quả kiểm tra lịch sử

Ngày 22/10/2026, sau sửa lỗi review: tất cả bộ kiểm tra dưới đây đã pass trên macOS, với Chrome
headless chạy frontend production. Dữ liệu được tổng hợp; không dùng kho dự
án thật hoặc gọi provider AI. Ảnh cuối tài liệu lấy từ lượt chạy production.

- TypeScript và production build.
- State checks: schema storage, sáu bước, input-only practice, draft cũ,
  tạo dự án đổi ID, save/AI thất bại, request lặp/sai ID, phiên tour cũ,
  reload, đổi dự án, cross-tab terminal state và hoàn tất.
- Frontend regression `progress.cjs`: parsing stream, deadline, giữ input,
  các bước lỗi/thành công và nhãn ngôn ngữ.
- Browser: đi đủ sáu bước, so sánh buffer trước/sau tour và đếm request ghi;
  không câu hỏi/không section/không feedback, câu trả lời còn thiếu/để sau,
  chọn lại ngôn ngữ khi analysis đã có, lỗi PUT trước AI và lỗi AI sau PUT.
- Browser: reload, đổi dự án, tab khác bỏ qua khi analyze đang chờ, storage
  hỏng/bị chặn, tải workspace lỗi và mất anchor trong lúc thẻ đang mở.
- Browser: Tab/Shift+Tab/Escape, focus sau thực hành/hoàn tất, ngăn bấm xuyên
  spotlight, desktop 1280×900, mobile 390×844 và viewport thấp 320×260.
- Browser regression review: Escape từ lời mời, ô đang nhập, thanh thực hành
  lúc AI đang chạy và trạng thái paused; không mất buffer hoặc bật lại tour
  khi kết quả đến muộn. Đóng thẻ trả về nút mở nếu còn tồn tại, nếu không về
  tiêu đề workspace. Thẻ vẫn nêu tên vùng đích khi spotlight bị ẩn.

Chưa kiểm chứng bằng trình đọc màn hình thật, bàn phím ảo trên thiết bị thật.
Safari thật đã pass smoke test (xem lượt kiểm thử đa trình duyệt bên dưới),
nhưng chưa chạy toàn bộ suite. Chưa thực hiện pilot 3–5 người mới; PR chờ review UX và
issue #22 vẫn mở cho nghiệm thu. Không dùng kiểm thử tour để kết luận chất
lượng AI hoặc tốc độ model.

## Đối chiếu plan trong lượt review PR #24

Review theo phạm vi MVP local một người dùng, có thể mở nhiều tab. Đã đọc
plan #22, reducer, component/dialog, các điểm gọi từ workspace, API lưu/stream
và kiểm thử liên quan. Ba lỗi dưới đây được tái hiện trên commit `8eb7ac9`
trước khi sửa, đều ở mức P2:

1. **Escape không dừng tour trong lúc thực hành/paused.** Handler cũ chỉ ở
   lời mời và dialog; focus ở ô nhập hoặc thanh tiếp tục vẫn giữ `waiting`.
   Đã bổ sung Escape cho lời mời/thanh tiếp tục đang hiện, dọn listener khi
   đóng, giữ focus ở ô nhập và không hủy request thật đang chạy.
2. **Đóng thẻ luôn trả focus về nút trợ giúp.** Mở từ lời mời hoặc Tiếp tục
   làm nút mở biến mất; plan yêu cầu fallback tiêu đề workspace. Đã nhớ nút
   mở và kiểm tra còn kết nối, hiển thị, enabled trước khi trả focus.
3. **Mất tên vùng đích khi viewport thấp.** Khi spotlight bị ẩn, tiêu đề
   “Bắt đầu câu chuyện đầu tiên” không cho biết nút thật là “Dự án mới”.
   Đã ghi tên control trong mô tả ở mọi kích thước, giúp đọc được cả khi
   thiếu spotlight và tránh đổi chiều cao thẻ theo trạng thái spotlight.

| Nhóm yêu cầu của #22 | Kết quả review |
| --- | --- |
| Mời người mới sau tải thành công; mở thủ công với dự án cũ | Khớp; kiểm tra workspace trống/có dữ liệu/tải lỗi |
| Sáu bước, anchor có điều kiện, brief mới ưu tiên hơn draft cũ | Khớp; state và browser checks |
| Thực hành 2/5 không cần save; 1/3/4 chờ đúng kết quả | Khớp; token phiên/request, lỗi PUT/AI, kết quả lặp/đến muộn |
| Reload, đổi dự án, storage hỏng và cross-tab dismissed/completed | Khớp; state/browser checks, không tự phát lại request |
| Không tự ghi dự án/gọi AI, giữ input và lỗi hiện có | Khớp qua call-site review, so sánh buffer và theo dõi request |
| Escape, trả focus, tên vùng đích khi bỏ spotlight | Đã sửa ba lỗi trên; browser regression pass |
| Responsive, accessibility và pilot | Keyboard/viewport mô phỏng pass; screen reader, bàn phím ảo thật và pilot còn chờ; Firefox/WebKit pass suite, Safari thật pass smoke |

Không còn lỗi chặn merge được xác nhận trong phạm vi kiểm tra này. Chưa
kết luận đạt toàn bộ nghiệm thu của issue #22 vì các kiểm tra thủ công nêu
trên chưa thực hiện. PR vẫn mở để người dùng quyết định merge.

## Kiểm thử Firefox và WebKit sau merge PR #24

Môi trường: macOS 26.6.2 (25G83), production frontend từ `dev` (`66ec6f4`),
Playwright 1.61.1 bên ngoài repository. Firefox là bản Firefox 151.0 do
Playwright cung cấp. WebKit 26.5 là engine kiểm thử của Playwright, **không
phải ứng dụng Safari**. Các API dự án đều được chặn bằng dữ liệu giả.

Kết quả ngày 22/10/2026 sau sửa lỗi:

| Trình duyệt / engine | Kết quả |
| --- | --- |
| Google Chrome 155.0.8059.85 | Pass toàn bộ suite hồi quy |
| Firefox 151.0 (Playwright build v1532) | Pass toàn bộ suite |
| WebKit 26.5 (Playwright build v2311) | Pass toàn bộ suite sau sửa lỗi Tab |
| Safari 26.6.2 (ứng dụng macOS) | Smoke pass: dialog, Tab/Shift+Tab, Escape, bước 2 → 3 và không ghi API; full suite còn chờ |

Suite gồm đủ sáu bước, không tự ghi/gọi AI, giữ buffer, câu hỏi có điều kiện,
lỗi lưu/AI, Escape/focus/Tab/Shift+Tab, reload/đổi dự án, tab khác bỏ qua khi
AI đang chờ, storage hỏng/bị chặn, mất anchor, viewport 1280×900, 390×844 và
320×260. TypeScript, production build, state checks và progress regression
cũng pass. Các viewport nhỏ là mô phỏng desktop, không nghiệm thu thiết bị
di động hoặc bàn phím ảo thật.

Phát hiện lỗi P2 trên WebKit trước sửa: Tab từ nút đóng thẻ có thể bỏ qua
các button và chuyển focus ra ngoài dialog. Handler cũ chỉ xử lý đầu/cuối
vòng Tab, còn dựa vào điều hướng mặc định giữa các nút. Bản sửa tự chuyển
focus cho mọi Tab/Shift+Tab giữa các button enabled; không đổi workflow,
storage hoặc lời gọi API. Test mới kiểm tra từng điểm dừng và quay vòng,
thay vì chỉ kiểm tra focus còn nằm trong dialog.

Safari 26.6.2 thật tạo session thành công qua `/usr/bin/safaridriver` sau khi
bật Allow remote automation. Smoke test pass: mở tour trên workspace có project,
Tab/Shift+Tab giữ focus trong dialog, Escape đóng tour, bước 2 → 3 sau
Thực hành, giữ ý tưởng chưa lưu và không có request ghi. Chưa đánh dấu Safari
đạt toàn bộ suite; issue #22 vẫn giữ mục chạy full Safari regression mở.

## Chạy lại tour 7 bước

Từ `frontend/` trong checkout sạch, chạy kiểm thử trạng thái và khởi động
bản build production:

```sh
npm ci
npm test
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8034 npm run build
npm run start -- --hostname 127.0.0.1 --port 3034
```

Trong terminal thứ hai, cài Playwright ngoài repository và chạy suite như CI.
Suite cần Google Chrome và dùng API dự án giả lập.

```sh
npm install --prefix /tmp/firstframe-tour-browser-tools --no-audit --no-fund playwright@1.65.1
NODE_PATH=/tmp/firstframe-tour-browser-tools/node_modules TOUR_TEST_URL=http://127.0.0.1:3034 node tests/onboarding-seven-steps.browser.cjs
NODE_PATH=/tmp/firstframe-tour-browser-tools/node_modules TOUR_TEST_URL=http://127.0.0.1:3034 node tests/contextual-guide.browser.cjs
```

Các suite kiểm tra desktop và mobile mô phỏng 320 và 390 px, gồm đi đủ bảy bước,
hoàn tất, focus khi thực hành, và chỉ tạo Story plan sau khi người dùng bấm
nút thật. File `onboarding.browser.cjs` vẫn cung cấp fixture dùng chung.
Khi chạy trực tiếp, bộ ca lịch sử trong file đó còn chờ các nút thuộc
giao diện Làm rõ cũ. Xem [bằng chứng R2b](release-r2b-onboarding-2026-11-24.md).

## Ảnh để review

![Tour trên desktop](assets/new-user-tour-desktop.png)

![Tour trên mobile](assets/new-user-tour-mobile.png)

Firefox 151.0 và WebKit 26.5 sau sửa lỗi bàn phím:

![Firefox desktop](assets/new-user-tour-firefox-desktop.png)

![Firefox mobile viewport](assets/new-user-tour-firefox-mobile.png)

![WebKit desktop — không phải Safari](assets/new-user-tour-webkit-desktop.png)

![WebKit mobile viewport — không phải Safari](assets/new-user-tour-webkit-mobile.png)

Safari 26.6.2 thật: smoke test read-only đã pass trên macOS 26.6.2; chưa có
ảnh vì lượt test tập trung vào keyboard và network, không phải chụp layout.
Full Safari regression vẫn là mục nghiệm thu mở.
