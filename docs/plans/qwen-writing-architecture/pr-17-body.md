# PR 17 · Cho tác giả biết phần cần kiểm và cách tiếp tục

Closes #710 · [Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`fix/writing-recovery-messages` → `dev` · Sau khi squash PR 9–16 · Nền thực hiện `4423873b0c3a4e67802dbf425d6ec5fdac6d0a72`. Kế thừa [#633](https://github.com/thomasMinh1995/firstframe-ai/pull/633).

- Nối `uiProblems.ts`, `runMessages.ts` và `WritingNotice.tsx` vào Workspace, bộ đọc khung, nháp, dàn cảnh và kịch bản. Giữ thông báo theo ngôn ngữ giao diện. Kiểm cả Hoàn tác và Làm lại trong `ContinuousSceneEditor.tsx` sau khi lưu tự động với fixture sẵn có.
- Dùng lại thông báo cạnh nội dung, mã lỗi #633 và nhãn VI/EN. Tách khung đã lưu nhưng góp ý lỗi, nội dung bị chặn và tín hiệu chưa đủ căn cứ. Trạng thái theo đúng lệnh và phiên bản. Có đường xem nguồn, quay lại, tự sửa hoặc thử có chủ đích. Không tự áp dụng. Nội dung và tiêu chí hiển thị theo mục 5 của kiến trúc.
- **Quay lui** — Trở về thông báo cũ vẫn giữ mã server, trạng thái và quyền chỉnh tay. Không đổi bộ chọn hoặc bản lưu.

Chạy trong `frontend/` với `node tests/writing-recovery.browser.cjs && node tests/first-story-plan-adoption.browser.cjs && node tests/dialogue-revision.browser.cjs && node tests/revision-targets.browser.cjs`.

- Trên `4423873b0` RED 6/6 ca thông báo thất bại. Lỗi chung che khuất lý do mâu thuẫn và góp ý sai ngôn ngữ. Lỗi rà cảnh từng che khuất lý do góp ý khung bị từ chối. Đã giữ riêng cả hai. Kiểm lại lý do sửa kịch bản sau khi tải lại. Sau khi lưu, thứ tự trường JSON làm mất Hoàn tác ở cả 320 và 390 px. So từng thuộc tính và thứ tự khối đã đưa kết quả từ 0/2 lên 2/2. GREEN cùng bài kiểm HTTP, luồng, nhận khung và sửa thoại. Mỗi kịch bản làm rõ gửi đúng một lần, kể cả khi đổi giao diện lúc chờ hoặc mất kết nối. Đổi cảnh, xem trước, quay lại, đọc bản nháp và mở lại không tự ghi hoặc gọi lại.
- Chrome 320, 390, 1440 px trên dữ liệu giả Vải đầu mùa. 27 ảnh, không tràn ngang. Tương phản thấp nhất cho thông báo 6,19∶1, nút 8,47∶1 và viền tiêu điểm 5,93∶1. Kiểm Tab, Shift+Tab, Enter, Space, Escape, trả tiêu điểm và tự sửa. Tách lỗi góp ý khỏi khung đã lưu và khỏi cảnh báo cần đọc. 30/30 ca điều hướng. Khi máy chậm, tự lưu từng chạy trước kiểm tra bộ đệm ở 390 px. Điều khiển đồng hồ của bài kiểm để xác nhận chưa ghi trước hạn và đúng một PUT sau hạn. Đã thử lại cả khi chờ thật 1,4 giây. Có 14/14 kiểm tra bổ sung trên React, 6/6 ca giao diện tắt bộ chọn với sáng tác tiếng Anh, 28/28 ca Dừng và đối chiếu trạng thái trợ lý.
- Trong bản sao local tắt dotenv, dùng SQLite và dataset tạm, provider giả. Toàn bộ backend 5902 qua, 1 bỏ qua, 7 cảnh báo. Frontend theo lockfile, kiểm kiểu, lint, 50 bộ test, build và diff sạch. Chrome 320, 390, 1440 px, bộ chọn tắt và bật, 16 tổ hợp ngôn ngữ, bàn phím, lưu chậm và 56/56 ca mobile.
- Diff thực tế `+457 / −42 = 499` dòng, gồm tài liệu và kiểm thử. Xem [kế hoạch](plan.md) và lịch sử PR liên kết với #710 để đối chiếu head, review, CI và SHA squash trên `dev`.
