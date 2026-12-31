# PR 4 · Tự nối một lần trong tab tạo bản nháp

Refs #353

Nhánh `feat/workspace-503-continue` vào dev · Sau PR 3 · dự toán 355/499 dòng. SHA tham chiếu `cdb033107b21cbccf2e0ec253fc9964b39dc8d5d`. Cập nhật SHA nền thực tế trước khi chạy.

## Phạm vi

frontend/app/DraftRunPanel.tsx, draftWorkflowActions.ts và test Workspace.

Dùng một timer của component chỉ cho run do chính tab vừa khởi tạo. Khi nhận chuyển trạng thái từ running sang bị từ chối đủ điều kiện, thêm jitter 0–5 giây một lần. Tận dụng inspect, continuationBody và continueRun. Đọc lại trước POST, xác nhận cùng run, revision, rejection, mốc và hàng đợi lưu sạch. Không tự gửi khi chỉ mở lại bản cũ. Dọn timer theo quy tắc trong plan.

## Kiểm thử và nghiệm thu

503 dừng tay → fake timer trước hạn 0 POST, đến hạn 1 POST auto_503, rerender không đặt lại. Kiểm thời gian client lệch, hủy, sửa chưa lưu, tab ẩn, unmount, mất mạng, phản hồi POST bị mất, 409, 429, nhận sự kiện cũ. Không phát lại POST khi chưa rõ kết quả.

```sh
(cd frontend && pnpm typecheck && pnpm test && pnpm test:browser:screenplay-mobile)
```

Áp dụng [ma trận, kiểm chung và cách khôi phục](plan.md). Trước khi mở PR ghi SHA, kết quả trước/sau, số dòng thực tế và bằng chứng đã lọc. Giữ cờ mặc định tắt. Chưa chạy.
