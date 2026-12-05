# Check bắt buộc cho browser test kịch bản mobile trên dev

Đã triển khai và xác nhận cấu hình ngày 05/12/2026.

## Mục tiêu

PR vào `dev` phải có check **Screenplay browser tests (320 px and 390 px)** đạt trước khi merge. Job kiểm tra các luồng viết, góp ý và đọc kịch bản ở hai khổ màn hình để phát hiện hồi quy trước khi mã vào nhánh chung. Lượt push lên `dev` chạy lại cùng bộ ca trên commit đã tích hợp.

## Kế hoạch triển khai

1. Duy trì một bộ browser test gồm 7 ca ở 320 px và 7 ca ở 390 px. Khi chạy cục bộ, dùng `npm run test:browser:screenplay-mobile` từ `frontend` sau khi khởi động fixture QA và frontend. [Bộ test](https://github.com/thomasMinh1995/firstframe-ai/blob/dev/frontend/tests/screenplay-mobile.browser.cjs) · [Hướng dẫn chạy](../../README.md)
2. Chạy bộ ca trên Chrome qua GitHub Actions cho mọi PR và khi push lên `dev`. Job build frontend với API localhost, dùng fixture QA hiện có với SQLite tạm và provider giả. [Workflow](https://github.com/thomasMinh1995/firstframe-ai/blob/dev/.github/workflows/screenplay-mobile.yml) · [Fixture QA](https://github.com/thomasMinh1995/firstframe-ai/blob/dev/backend/tests/ui_workspace_fixture.py)
3. Áp dụng ruleset `28806794` ở trạng thái **Active** cho `refs/heads/dev`. Required check dùng đúng tên job ở trên và nhận kết quả từ GitHub Actions, integration ID `15368`. [Ruleset trên GitHub](https://github.com/thomasMinh1995/firstframe-ai/rules/28806794)

## Phạm vi 14 ca

Mỗi ca bên dưới chạy ở cả hai khổ màn hình.

| Ca | Hành vi cần giữ được |
| --- | --- |
| Viết và lưu | Soạn lời thoại, tách và gộp đoạn, lưu rồi mở lại đúng nội dung. |
| Góp ý | Trích đúng bản nguồn và đưa focus về đúng đoạn đang viết. |
| Phạm vi phương án | Hiện cảnh và đoạn sẽ sửa ngay trên nút tạo phương án, rồi chỉ áp dụng thay đổi vào đoạn đã chọn. |
| Đọc và xuất PDF | Đọc đúng phiên bản, thấy đủ ngày giờ và tải lại đúng PDF đã chốt. |
| Bản đã lưu | Mở đúng Dàn cảnh nguồn và trả focus về nút đã mở. |
| Lỗi dịch vụ góp ý | Giữ bản kịch bản và cho người dùng thử lại chủ động. |
| Mất phản hồi góp ý | Tìm lại góp ý đã lưu mà không gửi trùng yêu cầu. |

## Nghiệm thu

- **PR** đạt 14/14 ca trên GitHub Actions. Bộ test và workflow được tích hợp qua PR #158. [Kết quả trên PR](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/47483152322/job/145558558828)
- **Push lên dev** đạt 14/14 ca ở lượt đầu sau khi merge PR #160, commit `dfbb6ce`. Backend, frontend và browser cũng đều đạt trên commit này. [Job mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/47485024310/job/145564565280) · [Checks #120](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/47485024388)
- **Quy tắc merge** đã được xác nhận qua cấu hình có hiệu lực của `dev`. Khi kiểm tra PR tiếp theo, đối chiếu mục **Checks** với commit mới nhất của PR và xác nhận GitHub hiển thị job mobile là bắt buộc. [Ruleset đang áp dụng](https://github.com/thomasMinh1995/firstframe-ai/rules/28806794)

## Xử lý khi job lỗi

1. Mở job theo SHA của PR hoặc commit vừa push và xác định bước lỗi trong phần cài dependency, build QA hoặc chạy bộ ca. Nếu bộ ca đã chạy, ghi tên ca lỗi và kích thước màn hình.
2. Tải artifact `screenplay-mobile-failure` để xem log API, log frontend và ảnh chụp của ca lỗi nếu đã tạo được. Nếu lỗi tái hiện, chạy lại qua fixture QA và mở PR sửa lỗi. Với lỗi hạ tầng tạm thời, chạy lại job trên cùng commit.
3. Xác nhận đủ 14/14 ca trên commit mới nhất trước khi merge. Khi đổi tên job, cập nhật tên check trong ruleset và xác nhận GitHub nhận đúng kết quả của job mới.
