# Giữ vị trí sau khi xoay trong lúc khám phá

[Issue #631](https://github.com/thomasMinh1995/firstframe-ai/issues/631) · Một [PR sửa lỗi](pr-1-body.md) từ `fix/tour-explore-rotation` vào `dev` trên nền `5c4ef7f89048a959c91ff94885a02d09bfaeef48`, đã có #626. Dự kiến thêm 100–230 dòng và xóa 10–40 dòng, tối đa 499 dòng cả tài liệu và kiểm thử.

## Mục tiêu và phạm vi

- Ở Lưu 7/7, mở Khám phá đề xuất và lịch sử hoặc Khám phá dàn cảnh rồi mới xoay. Giữ trọn điều khiển đang nhận tiêu điểm và viền, kể cả bên dưới thanh ghim. Với lịch sử, giữ cả tiêu đề nếu đủ chỗ. Khi có nhiều phiên bản, ưu tiên điều khiển được chọn. Không đóng phần vừa mở.
- Giữ nút Tiếp tục hướng dẫn trong tầm nhìn để trở về 7/7 trên cùng dự án. Nếu tác giả đã cuộn đọc hoặc chuyển tiêu điểm, tôn trọng vị trí mới. Đóng, bỏ qua, chuyển bước hay đổi dự án phải kết thúc theo dõi. Giữ nguyên trạng thái chờ, lỗi và thử lại của tour.
- Dùng lại phép đo vùng nhìn của Workspace và lời nhắc hiện có theo DESIGN.md. Tránh lấy lại tiêu điểm, thêm chuyển động hoặc buộc cuộn trong lúc đọc. Giữ nguyên nhãn, màu, dữ liệu, API và các bước khác.
- Dùng dự án Lá thư trong `docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json` như #626, có kịch bản, kể cả trường hợp lịch sử trống. Dùng Vải đầu mùa trong README cho hồi quy các bước khác.

## Trình tự và kiểm chứng

1. Tạo worktree cách ly, tắt dotenv, chỉ dùng API mô phỏng và SQLite tạm của fixture QA. Từ `frontend/` chạy `npm ci --offline`, dựng với `NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true`, Playwright 1.65.1 và Chrome. Trước khi sửa, chạy riêng ca xoay mới trong `tests/guide-save-browser-helpers.cjs`. Kỳ vọng lịch sử dưới màn 844 × 390 và nút thông tin bị cắt ở 667 × 375 tiếng Anh. Đo trước thao tác có thể tự cuộn.
2. Sửa rồi chạy lại cùng kỳ vọng. Kiểm hai chiều, màn 320, 360, 375, 390 px và desktop, Việt và Anh. Kiểm bằng bàn phím và chạm, tương phản, giảm chuyển động, tiêu điểm khi tiếp tục, cuộn tay, và không phát sinh ghi khi xem.
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` rồi các bộ tour, ngôn ngữ, Bot và kịch bản mobile. Đối chiếu diff và số dòng trên `origin/dev...HEAD`. Mở PR nháp, tự review trên GitHub và theo dõi CI đúng SHA.

## Triển khai và kết quả

- Lỗi xảy ra **sau** khi mở đích. Lần đo khi vừa chọn Khám phá đúng ở chiều dọc. Khi xoay, chiều cao thanh ghim và khối công cụ có thể thay đổi ở các lượt bố trí khác nhau. Phép đo cũ không còn đúng, nhất là khi vượt mốc 760 px.
- Dùng lại `ResizeObserver` và `revealSceneInViewport` của luồng lượt nháp. Khi tour đang tạm dừng ở Lưu, theo dõi thêm kích thước khối công cụ cho đúng đích của dự án. Giữ cách căn đầu cho lượt nháp. Chỉ căn lại nếu đích vẫn nhận tiêu điểm, chưa cuộn đi. Hủy theo dõi khi đổi luồng.
- Chạy trên Chrome 159 và Playwright 1.65.1. Cài `npm ci --offline --no-audit --no-fund` từ lockfile, tắt dotenv, frontend và API kiểm thử chỉ trên loopback. Dữ liệu dự án và tài khoản mô phỏng. Màn di động là giả lập trên Chrome.

### Tái hiện độc lập

Bật `NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true`, đặt `TOUR_TEST_URL` trỏ tới frontend đã build ở local và đặt `NODE_PATH` tới Playwright như trong CI. Từ `frontend/`, dùng helper mới trên ứng dụng tại `5c4ef7f` rồi trên bản sửa. Lệnh sau chạy hai ca đại diện trong 14 lượt kiểm.

```sh
node <<'JS'
const { chromium } = require('playwright');
const { checkExplore } = require('./tests/guide-save-browser-helpers.cjs');
(async () => {
  const browser = await chromium.launch({channel: 'chrome'});
  try {
    for (const args of [[390, 844, 'history', false], [375, 667, 'outline', true]]) {
      await checkExplore(browser, ...args, {rotate: true, mobile: false})
        .catch(error => { console.error(error.message); process.exitCode = 1; });
    }
  } finally { await browser.close(); }
})();
JS
```

| Khi đang khám phá ở 7/7 | Trước sửa, vị trí dọc | Sau sửa, vị trí dọc |
| --- | --- | --- |
| Lịch sử, VI, 390 × 844 sang 844 × 390 | 746–763 px, ngoài màn hình | 254–271 px |
| Nút thông tin dàn cảnh, EN, 375 × 667 sang 667 × 375 | 352–396 px, mất 21 px | 194–238 px |

- Cả 14 ca ban đầu đỏ vì điều khiển hoặc viền tiêu điểm nằm ngoài màn hình. Cả 14 ca xanh sau sửa. Mở rộng thành 32/32 tổ hợp của 4 cỡ, 2 đích, 2 ngôn ngữ và 2 chế độ Chrome. Đo trước khi có thao tác tự cuộn. Kiểm 15 điểm trên điều khiển, tiêu đề nếu đủ chỗ, trạng thái mở, thanh ghim và nút tiếp tục. Không có yêu cầu ghi dự án.
- Tương phản chữ trên nền của mục lịch sử đạt 15,08∶1, thông tin dàn cảnh 8,88∶1, lời nhắc 5,95∶1 và nút tiếp tục 9,84∶1. Viền trên nền xung quanh đạt 6,47∶1 và 5,94∶1 ở hai ca trên.
- Đã đi cả 7 bước bằng bàn phím ở 320, 390 và 1280 px. Dùng Tab, Enter, Shift+Tab quay về Tiếp tục, rồi Escape. Có viền khi chọn, trở về tiêu đề Lưu 7/7 khi tiếp tục và về tiêu đề Workspace khi đóng sau tiếp tục. Kiểm thêm thao tác chạm, chuột, chuyển động mặc định và giảm chuyển động. Sau khi nhấn Home hoặc đổi tiêu điểm, xoay lần nữa vẫn ở vị trí người đọc chọn.
- Kiểm bổ sung bằng 8 kịch bản và 68 lần đo, gồm xoay liên tiếp và lịch sử 5 phiên bản. Hai ca có lịch sử dài lúc đầu không tải được dự án vì ID mẫu sai định dạng. Đổi sang UUID hợp lệ trong dữ liệu kiểm, chạy lại đủ 8 ca đều đạt.

### Kiểm trước khi mở PR

- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, gồm 47 bộ kiểm thử frontend.
- `node tests/onboarding-seven-steps.browser.cjs` đạt 67/67. `node tests/contextual-guide.browser.cjs` đạt 4/4, gồm chuyển dự án và điều kiện thực hành.
- `node tests/ui-language.browser.cjs` và `node tests/ui-language.browser.cjs --disabled` đạt trên hai bản build tương ứng.
- `pnpm test:browser:screenplay-mobile` đạt 56/56 ở 320 và 390 px với SQLite tạm riêng và dịch vụ giả lập của `backend/tests/ui_workspace_fixture.py`. Bản sao bộ kiểm thử dùng cổng loopback riêng. Trước #633, lượt đầu 54/56 vì hết 10 giây khi đọc hoặc mở dự án ở 390 px trong `luu-thoi-luong-brief` và `cau-truc-gop-y`. Chạy lại toàn bộ với SQLite mới, giữ nguyên kỳ vọng và thời gian chờ.
- `node tests/authentication.browser.cjs` đạt với Firebase giả lập của CI. Kiểm lại các ca xoay sau đăng nhập Google mô phỏng đạt 32/32. Chưa kiểm trên staging hoặc điện thoại thật.
- `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` từ thư mục gốc. Tổng 7 tệp, +213/−17, 230 dòng.

## Kiểm lại PR #632

- Trên `b848aee`, cuộn mạnh lên đầu lịch sử rồi tiếp tục tour và mở ngay dàn cảnh. Chrome vẫn có thể nảy ở mép trang sau khi chuyển tiêu điểm. Chỉ cần dịch 1 px, bộ theo dõi đã coi đó là thao tác cuộn mới. Xoay sang 667 × 375 làm nút rơi xuống 353–397 px.
- Chạy `checkExploreAfterScroll` trong `tests/guide-save-browser-helpers.cjs` qua `node tests/ui-language.browser.cjs`. Ở bản cũ, 3/3 lượt độc lập tái hiện lỗi ngoài vùng nhìn. Ở bản sửa, 3/3 lượt độc lập đạt trên local và 3/3 đạt sau đăng nhập Google mô phỏng. Ca này kiểm cả lúc rời từng đích khám phá.
- Chỉ tắt hiệu ứng nảy theo chiều dọc khi thanh tiến độ được ghim trong hai màn Khám phá ở Lưu. Khi quay lại tour, trình duyệt lấy lại hành vi ở mép trang. Khi đang khám phá, kéo để làm mới trang có thể tạm ngừng trên trình duyệt hỗ trợ thao tác đó. Cuộn nội dung vẫn hoạt động. Giữ nguyên cách phát hiện cuộn tay, tiêu điểm và luồng nháp.
- Đã tích hợp `dev` tại `2c62fda6a3f03994dd077d2302e24a9e12f96412` sau #633. Chạy lại chuỗi kiểm frontend và các bộ trình duyệt nêu trên với fixture mới. Kiểm thêm 12 ca cuộn nhanh bằng chuột và bàn phím trong Chrome. Dự toán phần cập nhật dưới 95 dòng thêm và xóa.
