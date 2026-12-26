Refs #725

- [Kế hoạch](plan.md) cho `fix/distinguish-prop-motion-from-hand-stop` vào `dev`. Giữ các ràng buộc về chủ thể, số lần, đại từ và thoại. Nhận diện hành động đã xảy ra trước mốc trong một câu. Cấm dùng chính mốc dừng làm bằng chứng cho hành động. Kiểm cả thao tác sau mốc trong cùng câu.
- Kiểm đỏ và xanh trong môi trường riêng, nhóm liên quan, frontend, Chrome 320/390 và CI. Phát lại mẫu cũ, kiểm sáu ca staging theo metric v1 và Langfuse.
