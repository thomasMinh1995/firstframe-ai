## Bảo vệ ba phiên bản staging khi thiếu chỗ

Closes #445
Closes #446

[Issue tổng #428](https://github.com/thomasMinh1995/firstframe-ai/issues/428) · [Kế hoạch](https://github.com/thomasMinh1995/firstframe-ai/blob/fix/staging-cleanup-retain-three/docs/plans/staging-cleanup-bot/plan.md) · `fix/staging-cleanup-retain-three` → `dev`.

- Bảo vệ `current`, `previous` và các bản tốt gần nhất để có ít nhất ba SHA riêng biệt khi đủ lịch sử. Không dùng bản hỏng hay SHA trùng để thay thế một bản tốt.
- Kiểm tra trước SCP và khi kết thúc deploy, dry-run, apply, chạy lặp, báo cáo và khả năng phục hồi.
- Baseline `e87e609`. Cả 10 test trong `test_retention.py` đều tái hiện lỗi trên dev và đạt sau sửa. Trước sửa, `prepare` trả 0 sau khi xóa bản thứ ba. Sau sửa, giữ bản này và trả 1 khi vẫn thiếu chỗ.
- Python 3.12, 3.13, 3.15 đều đạt 59 test staging và 25 test đồng bộ. Test Docker với ba bản cần giữ và một bản có thể dọn chạy trên GitHub. Đã thử 11 ca deploy, 18 ca CLI và ba lượt deploy liên tiếp trong môi trường cách ly.
- Đã qua typecheck, lint, 39 bộ test frontend, build, Bash, actionlint và ShellCheck của trình cài với biến giả. Còn cảnh báo SC2034 có sẵn trong `smoke.sh`, tệp này không thay đổi.
- `git diff --check` và đối chiếu số dòng 326/499.
- Chưa kích hoạt xóa thật. #447 và #448 theo dõi vận hành sau duyệt. Không đổi WIF, lịch hoặc main.
