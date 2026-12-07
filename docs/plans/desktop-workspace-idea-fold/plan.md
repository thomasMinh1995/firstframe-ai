# Fix · Hiện trọn ô ý tưởng của dự án mới trên desktop

- Mục P3 còn lại của đợt rà Workspace sau PR #207. Theo dõi tại [issue #218](https://github.com/thomasMinh1995/firstframe-ai/issues/218).
- Nhánh `fix/desktop-workspace-idea-fold` từ `origin/dev` tại `933de10b96a27c320598755a76b3bde5cd143284`. Một PR độc lập vào `dev`, dự kiến 140–210 dòng thêm và xóa, tối đa 499. Dùng [mẫu thân PR](pr-1-body.md).

## Phạm vi và nghiệm thu

1. Ở 1440×900, toàn bộ ô ý tưởng nằm trong vùng nhìn ngay đầu trang, kể cả sau khi tạo dự án từ bộ chọn và khi mở lại dự án trống. Kiểm chế độ cục bộ và tài khoản Google tên dài.
2. Thu bộ chọn sau khi tạo thành công và đưa tiêu điểm về dòng tóm tắt nếu người viết tạo bằng bàn phím. Đặt bộ chọn phần và các nút cạnh nhau ở desktop trong bước Chất liệu để đưa nội dung lên sớm hơn.
3. Giữ chiều cao ô nhập, trợ giúp, lưu và lối xem dự án mẫu theo [DESIGN.md](../../../DESIGN.md). Giữ các ca Google và cục bộ ở 320×900, 390×900.

## Trình tự và cách kiểm

1. Thêm ca cục bộ `node tests/workspace-desktop-idea.browser.cjs` với SQLite tạm vào suite context. Mở rộng `node tests/authentication.browser.cjs` với Firebase và API giả lập. RED trên hai build production của dev ở 1440×900 khi mép dưới ô nhập vượt 900 px. Giữ các kỳ vọng mobile đang có.
2. Dùng chung hành vi thu bộ chọn sau khi tạo và thu gọn bố cục công cụ của Chất liệu trên desktop. Giữ các lối thao tác hiện có.
3. GREEN với cùng phép đo và kiểm tiêu điểm. Chạy suite context, Google, onboarding, browser mobile và `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff toàn PR rồi mở vào `dev`.

## Kết quả kiểm thử

- RED tại `933de10` ở 1440×900. Cục bộ qua khỏi mép dưới khi vừa tạo (985 px). Google giả lập với tên dài vượt mép dưới cả khi vừa tạo (1.037 px) và khi mở lại (946 px).
- GREEN trên Chrome với hai build production. Mép dưới ở 822 px trong chế độ cục bộ (SQLite tạm) và 874 px trong chế độ Google (Firebase/API giả lập), cả khi tạo và mở lại từ đầu trang, không cuộn. Ô nhập vẫn cao khoảng 152 px. Tạo bằng Enter thu bộ chọn và trả tiêu điểm về tóm tắt.
- Google ở 320×900 và 390×900 tiếp tục qua, cùng luồng đổi tài khoản và quyền Công cụ. Suite context, hướng dẫn bảy bước và chuỗi typecheck, lint, 31 bộ test frontend, build production và diff đều qua.
- Browser mobile cục bộ qua 46/46 ca ở 320 px và 390 px với fixture SQLite tạm.
