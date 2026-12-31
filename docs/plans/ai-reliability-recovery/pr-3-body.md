# PR 3 · Thông báo chờ và quyền dừng trong Workspace

Refs #353

Nhánh `feat/workspace-503-wait` vào dev · Sau PR 2 · dự toán 230/499 dòng. SHA tham chiếu `cdb033107b21cbccf2e0ec253fc9964b39dc8d5d`. Cập nhật SHA nền thực tế trước khi chạy.

## Phạm vi

frontend/app/draftRunsApi.ts, DraftRunPanel.tsx, runMessages.ts và frontend/tests.

Đọc trường tùy chọn, chuẩn bị phần hiển thị có thời hạn, hành động Bỏ qua tự thử và Dừng tạo kịch bản. Chỉ render khi có timer thực từ PR 4, mặc định ẩn. Giữ thông báo incomplete và khả năng đọc, chọn, xuất khi ready. Không tạo trạng thái run mới.

## Kiểm thử và nghiệm thu

Thiếu cách thể hiện lịch → kiểm hiển thị với thời gian giả, không hiển thị nếu mất trường, không tự thông báo từng giây qua aria-live, đúng tên cảnh. Kiểm ready còn cảnh báo và tiếp tục tay đúng can_continue. Chưa phát POST mới.

```sh
(cd frontend && pnpm typecheck && pnpm test)
```

Áp dụng [ma trận, kiểm chung và cách khôi phục](plan.md). Trước khi mở PR ghi SHA, kết quả trước/sau, số dòng thực tế và bằng chứng đã lọc. Giữ cờ mặc định tắt. Chưa chạy.
