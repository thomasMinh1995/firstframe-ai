## Giữ việc chuẩn bị ở trước thao tác chính trong Story Plan

Refs #740
Refs #725

- Nhánh `fix/keep-preparation-before-completed-work` vào `dev`, độc lập với #729. [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/keep-preparation-before-completed-work/docs/plans/keep-preparation-before-completed-work/plan.md).
- Chỉ xử lý phần đề xuất làm lại bước đã kết thúc. Tôn trọng văn bản gốc, trường hợp người viết muốn làm lần nữa, cử chỉ góp tay và cả hai điểm dừng. Kiểm lời đồng ý đúng chủ thể trước khi thu, kể cả khi đã có một cử chỉ khác trong cùng câu.
- Đối chiếu đề xuất cũ và dữ liệu tổng hợp. Kiểm đỏ rồi xanh, backend, frontend, Chrome 320/390, CI và diff. Bằng chứng riêng ngoài Git.
- Giữ lần dịch có hướng sau khi mở trang và trước trở ngại. Phân biệt thao tác đó với việc dời thiết bị ở cảnh sau. Chỉ tính nút Bắt đầu ghi khi đúng người bấm sau đồng ý.
