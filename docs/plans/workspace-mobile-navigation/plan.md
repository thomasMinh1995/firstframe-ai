# Task 5 · Tinh gọn Workspace trên mobile

Loại `fix` · Issue #170 · PR vào `dev`

- Nhánh `fix/workspace-mobile-navigation`, tạo từ `dev` tại `a971cb30c6b524217254ab9f880899f6c2083a31`.
- Phạm vi một PR dưới 500 dòng thêm và xóa. Mẫu nội dung PR tại `pr-1-body.md`.

## Hành vi mong đợi

1. Ở 320 px và 390 px, Workspace hiện tên chính xác bước đang làm. Một nút mở danh sách đủ sáu bước, giữ trạng thái hiện tại và chỉ mở được bước có nội dung. Chọn bước sẽ thu danh sách và đưa tiêu điểm đến bước đó.
2. Ô Phần cần sửa đưa người viết thẳng đến nơi đã chọn. Gỡ nút Mở trùng trên mobile. Tiến độ và các phiên bản đã giữ vẫn có thể mở.
3. Với dự án mới, ô nhập ý tưởng hiện sớm hơn, nằm trong màn hình đầu ở chiều cao kiểm thử 900 px. Giữ lối mở tạo nháp tự động, Dự án mới và tùy chọn lưu.
4. Dùng lại bước hiện hành của Workspace, hỗ trợ các luồng quay lại nguồn đã có, giữ điều hướng đầy đủ trên desktop.

## Trình tự

1. Thêm ca browser chung cho 320 px và 390 px. Chạy bản production từ `dev` với ca mới để thấy lỗi do thiếu nút điều hướng gọn.
2. Tinh gọn thanh điều hướng và công cụ trên mobile. Cập nhật cách mở bước của các ca cũ, giữ nguyên kỳ vọng của chúng.
3. Chạy lại suite mobile với fixture QA và SQLite tạm. Chạy trong `frontend`: `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm tra bản production và kích thước diff, điền kết quả vào thân PR, rồi mở PR vào `dev`.

## Kết quả kiểm chứng

- RED trên `a971cb30c6b524217254ab9f880899f6c2083a31`: `pnpm test:browser:screenplay-mobile` qua 22/24. Hai ca mới lỗi vì thiếu nút cho biết bước hiện hành, ở cả 320 px và 390 px. Cả 22 ca cũ qua.
- Dự án QA trống ở chiều cao 900 px: cạnh trên ô ý tưởng từ 1.170 xuống 710 px tại 320 px và từ 1.116 xuống 672 px tại 390 px. Toàn bộ ô hiện trong màn đầu ở cả hai kích thước.
- Cổng kiểm tra local đã qua: typecheck, lint, 31 suite frontend, production build và diff check. Các ca góp ý Story plan và hướng dẫn bảy bước cũng qua trên bản production.
- GREEN trên bản production của nhánh này: `pnpm test:browser:screenplay-mobile` qua 24/24, mỗi kích thước qua 12/12. Dùng Chrome và SQLite tạm do fixture QA tạo.

## Sửa bố cục sau lượt CI đầu của PR #171

- Baseline `5ebf0db` trên GitHub Actions: ca `dieu-huong-workspace` ở 320×900 px đo đáy ô ý tưởng ở 910,53 px. Cùng ca ở 390×900 px qua.
- Đặt quy tắc giãn cách của bước Chất liệu cạnh CSS dùng chung của các bước Workspace. Dùng selector riêng cho bước này để padding chung của form không lấn quy tắc mobile. Giảm khoảng đệm quanh các trường và giữ chiều cao ô nhập.
- Giữ nguyên bộ test, gồm yêu cầu toàn bộ ô nằm trong 900 px. Chạy cổng kiểm tra local và suite browser tại 320 px và 390 px với SQLite tạm. Cập nhật PR #171 trên cùng nhánh và squash vào `dev` sau khi toàn bộ check xanh.
- Bản sửa qua 24/24 ca browser local với kỳ vọng cũ. Trong bản production local, đáy ô ý tưởng ở 858 px tại 320 px và 801 px tại 390 px. Typecheck, lint, 31 suite frontend, production build và diff check đều qua.
