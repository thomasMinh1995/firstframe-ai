# Tinh gọn dự án, tài khoản và công cụ phụ

- Loại **fix**. Issue [#180](https://github.com/thomasMinh1995/firstframe-ai/issues/180).
- Nhánh `fix/project-account-tools-ux` từ `dev` tại `04fd91d94172532b67794f7e12fc9bfa0713a009`.
- Một PR vào `dev`, dự toán 350 dòng thêm và xóa, tối đa 499. PR #179 đã vào baseline.

## Phạm vi và tiêu chí nghiệm thu

1. Ghi nơi lưu ngay trong bộ chọn dự án ở Không gian viết và Bản đã lưu. Chế độ cục bộ ghi máy đang chạy FirstFrame. Chế độ Google ghi tài khoản Google. Thanh tài khoản gọn và giữ lối đăng xuất cùng cảnh báo xác nhận lại phiên.
2. Đặt **Xem dự án mẫu** ở trạng thái chưa có dự án và dưới ô ý tưởng của dự án mới. Mẫu dùng nội dung minh họa có sẵn, mở thẻ riêng để giữ phiên viết và đọc được mà không cần gọi API.
3. Đưa Demo nội bộ, Dataset và Prototype vào `/tools`, từ liên kết phụ cuối Không gian viết và Bản đã lưu. Trong chế độ Google, chỉ quản trị viên thấy và mở khu vực công cụ. Giữ nguyên các đường dẫn công cụ cũ và quyền của chúng.
4. Kiểm ở 320 px và 390 px để chắc rằng bộ chọn, tên tài khoản dài, thanh công cụ và trang mẫu đều vừa màn hình. Giữ nguyên hành vi lưu và kỳ vọng của các ca hiện có.

## Kiểm chứng

- RED trên SHA dev ở trên trước khi đổi giao diện. Thêm ca `du-an-va-cong-cu` vào `pnpm test:browser:screenplay-mobile`, kỳ vọng nội dung nơi lưu đúng, mẫu nằm ở bước bắt đầu và bộ công cụ chuyển ra khỏi header. Thêm ca hai chiều rộng vào `node tests/authentication.browser.cjs`, kỳ vọng Google có nhãn đúng và phân biệt quyền thường/quản trị.
- GREEN cùng ca và kỳ vọng. Dùng SQLite riêng từ fixture QA cho cục bộ và tài khoản Google tổng hợp từ fixture Firebase/API hiện có. Giữ ca lỗi tải SDK, xác nhận lại phiên, đổi tài khoản, đăng xuất và kiểm soát truy cập.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` từ frontend.

## Kết quả trên baseline

- Cục bộ có 34/36 ca đạt. Hai ca mới ở 320 px và 390 px đỏ vì bộ chọn vẫn ghi “lưu cục bộ trên máy này”.
- Hai ca Google đỏ vì Bản đã lưu chưa hiển thị nơi lưu theo tài khoản. Kiểm thử dùng SDK và API giả lập.
- Suite onboarding cũ `onboarding.browser.cjs` dừng ở bước tìm nút **Tiếp tục** trên cả baseline và bản sửa. Suite onboarding bảy bước đang dùng trong CI được kiểm tra riêng.
