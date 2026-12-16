# Viết & sửa · Không gian viết theo cảnh

Tính năng [#491](https://github.com/thomasMinh1995/firstframe-ai/issues/491) · [PR 1](pr-1-body.md) · `feat/screenplay-writing-studio` → `dev`.
Baseline `31cc0a2efd5b4e7e79e3210fde4bd7a8e7550c98`. Một PR độc lập dự toán 460 dòng thêm + xóa, tối đa 499. Kế thừa [#426](../indigo-peach/plan-writer.md) đã vào dev. Không đổi API, dữ liệu, thư viện hay bảng màu.

## Phạm vi và nghiệm thu

- Dùng [Vải đầu mùa](../../../frontend/app/sampleProject.ts) và fixture Lá thư ngày mưa. Theo [DESIGN.md](../../../DESIGN.md), giữ Indigo & Peach, chữ Courier, tên bước, thanh lưu và nguồn thật. Ảnh theo dự án, không gán tranh mẫu cho phim khác.
- BoardUI gợi ý đặt danh sách cảnh bên trái, trang viết ở giữa, trợ lý theo cảnh bên phải. Màn hẹp dùng danh sách gọn và hộp thoại hiện có. Chưa có kịch bản thì bắt đầu từ dàn cảnh. Chưa chọn cảnh thì chỉ dẫn chọn.
- Tập trung thu hai vùng phụ, giữ vị trí nhập và nháp. Cho chuyển cảnh trước/sau, đếm từ, thêm hành động hoặc lời thoại và hoàn tác. Cấu trúc cảnh tiếp tục theo Dàn cảnh.
- Transitions.dev gợi ý chuyển động ngắn tại vùng đổi, tôn trọng giảm chuyển động. beUI gợi ý phản hồi khi nhấn, chờ, thành công hoặc lỗi. Dùng trạng thái lưu thật, giữ đường kiểm tra và thử lại khi gặp lỗi.
- Giữ nguồn, lịch sử, góp ý, đối chiếu, hình phác và đọc/xuất. Cho xem thay đổi trong cảnh trước khi nhận, quay lại không ghi. Nguồn thay đổi chặn xác nhận, phản hồi cũ không chiếm cảnh khác.

## Thứ tự và kiểm thử

1. Trên baseline, chạy ca mới trong `pnpm test:browser:screenplay-mobile`. Mong đợi đỏ vì thiếu Tập trung, xanh khi gõ, chuyển chế độ, đổi cảnh và thêm đoạn không làm mất nội dung.
2. Triển khai trình viết và điều hướng, rồi nối trợ lý với xem trước. Dùng CSS và component hiện tại. Giữ xử lý phiên bản và xác nhận ở luồng hiện hành.
3. Checkout sạch, `npm ci` theo lockfile. Tắt dotenv, dùng `backend/tests/ui_workspace_fixture.py` với SQLite tạm và dịch vụ giả. Thử bàn phím, cảnh dài, tiêu điểm, giảm chuyển động, tương phản, tràn ở 320/390 px và bố cục desktop.
4. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, bộ mobile và các ca nguồn, đối chiếu, sửa thoại. Rà diff so với dev, mở PR nháp, tự review và theo dõi CI.

## Kiểm chứng tại máy

- Đỏ tại `31cc0a2` với `pnpm test:browser:screenplay-mobile`, đạt 48/52. Ở cả 320 và 390 px, `trang-viet-tap-trung` thiếu nút Tập trung và `xac-nhan-phuong-an` thiếu Xem trong mạch cảnh.
- Xanh 52/52 với cùng lệnh trên Chrome, 320×900 và 390×900, giảm chuyển động. Đã kiểm nháp, đổi cảnh khi chờ, thêm đoạn, hoàn tác, làm lại, xem rồi quay lại và chặn lưu khi nguồn đổi. Lên 1440×900, ba vùng tách biệt.
- Bàn phím ở ba kích thước trên. Tab có viền rõ, Enter mở công cụ và đến đúng góp ý, Esc đóng và trả tiêu điểm. Tập trung giữ vị trí nhập. Đo theo WCAG 2.2 AA, chữ chính trên giấy 15,08:1, chữ phụ ≥ 6,24:1, chữ nút chính 9,84:1, viền focus ≥ 5,66:1 trên các nền đã kiểm.
- Cài bằng `npm ci --offline --no-audit --no-fund`. Fixture mới với `PYTHON_DOTENV_DISABLED=1`, SQLite tạm, AI mô phỏng. Chuỗi kiểm frontend ở bước 4 đạt, gồm 40 bộ test. Bỏ hai thay đổi cấu hình do Next sinh khi build.
- Chạy `node tests/<tên>.browser.cjs` với `screenplay-context`, `screenplay-assistance-source-context`, `screenplay-assistance-action-order`, `dialogue-revision` và `screenplay-image-panel`, đều đạt. Đã đối chiếu văn bản thoại sau khi hoàn tác với bản gốc.
- Dự kiến lên [PR nhánh viết theo cảnh](https://github.com/thomasMinh1995/firstframe-ai/pulls?q=is%3Apr+head%3Afeat%2Fscreenplay-writing-studio) với 437 dòng thêm + xóa. Kiểm lại SHA, diff và các workflow Checks, Screenplay mobile trên GitHub trước khi bàn giao.
