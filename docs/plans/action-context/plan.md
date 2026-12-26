# Kiểm hành động theo ngữ cảnh

Refs #725

Một PR `fix/verify-action-context` → `dev`, nền `4c80f544375dacdf55d58c2cf63cf02f578ff954`, dự kiến 155–250 dòng. Tiếp nối #831.

1. Phân biệt công việc đang làm ở đúng nơi với dự định, hồi tưởng, chỉ có đạo cụ hoặc người khác làm.
2. Tận dụng quan sát hiện có khi thiếu một động tác chuyển vật. Kiểm vật, người, hướng, trình tự, hành động sớm hay lặp. Giữ nguyên ràng buộc đã có.
3. Nối cử chỉ với hiệu lệnh dừng rõ ràng của cùng người trong một hoặc hai câu kề nhau sau phần trình bày, trước khi dừng. Cử chỉ đơn lẻ không đủ.

Dùng ví dụ tự tạo và đối chứng âm. Chạy các lệnh trong thân PR, chứng minh đỏ trên nền, xanh sau sửa. Giữ nháp cũ đọc được. Không thêm model, trường lưu, prompt, retry hay dịch vụ. Review diff và chờ CI trước khi squash.

QA độc lập phát lại #704 (44/44), #813 (chặn nhầm ≤2/9, lọt ≤1/4), #827 (chặn nhầm ≤1/8, lọt 0/3, B đủ hai cảnh), giữ kín A/B. Chỉ dùng lại phản hồi nếu cùng stage, input, prompt và schema. Báo riêng trường hợp chưa xác minh.

Sau khi Staging và HTTPS xanh, xác nhận SHA và cây mã, chốt báo cáo ngoại tuyến. Theo quyết định ngày 26/12, tạm bỏ lượt sinh sáu ca do dự án còn 13/500 lượt, dưới mức dự phòng 96. Không chạy sau khi đặt lại hạn mức. Giữ #725 mở, chưa có điểm v1 mới.

Khi có đợt nghiệm thu riêng, giữ quy trình sáu ca v1 của #831 với một đầu mối QA, không chạy bù, không đổi billing. Mục tiêu 6/6 liên tục, 58/58 mốc, 13/13 điểm dừng, đủ PDF 120–180 giây, thoại không lặp, khớp 100% trace. Chấm v1.1 riêng.
