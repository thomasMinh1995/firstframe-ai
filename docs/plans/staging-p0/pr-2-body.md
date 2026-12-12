Closes #338

Ưu tiên Langfuse Cloud gói Hobby cho staging. Giữ Langfuse local để phát triển và xem lại lịch sử. Chưa triển khai VM riêng cho Langfuse.

- Nhánh `infra/provision-staging-langfuse` → `dev`. Dự toán 140 dòng. Chờ #337.
- Kiểm `langfuse_setup` · Chưa có project riêng → dùng Langfuse Cloud Hobby, gửi và đọc lại trace QA qua HTTPS, giữ lịch sử local.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.

## Tiêu chí nghiệm thu
- [ ] Xác nhận vùng lưu dữ liệu và hạn mức gói miễn phí theo [bảng giá Langfuse](https://langfuse.com/pricing). Ghi quyền truy cập, thời gian xem lịch sử, chính sách lưu và xóa dữ liệu, cách thu hồi khóa. Không tự nâng gói khi hết hạn mức.
- [ ] Dùng project và bộ khóa riêng cho staging. Phân biệt lượt benchmark với lượt sử dụng thông thường bằng nhãn trên trace.
- [ ] Gửi một trace hư cấu qua HTTPS, đọc lại đúng ID và nhãn trong project staging. Xác nhận lịch sử local vẫn còn và phép thử không chứa dữ liệu người dùng thật.
