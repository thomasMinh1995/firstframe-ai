# Chọn model theo công đoạn · #354

Một PR `feat/route-models-by-workflow-stage` vào `dev`, nền `1858c59506c684ba9b977af7ef0137e39addb7b4`, dự toán 370–490 dòng. [Thân PR](pr-1-body.md). Refs #354 vì còn nghiệm thu Staging. Giữ [đối chứng #355](../benchmark-gemini-by-stage/plan.md) và mặc định một model.

1. Kiểm cấu hình trước khi gửi. Cho phép chọn độc lập Planner, sinh dàn cảnh, kiểm điểm dừng, Writer và Critic. Mỗi bước chưa chọn kế thừa cấu hình chung. Dùng chung bộ chọn cho từng bước và nháp tự động.
2. Chỉ gửi yêu cầu kiểm điểm dừng đến bộ kiểm. Lần sửa vẫn thuộc bước sinh. Giữ bộ lọc và hạn mức dùng chung. Khóa cấu hình thực trong checkpoint, giữ nháp cũ khi chưa đặt lựa chọn mới. Không tự gửi lại kết quả chưa rõ.
3. Kiểm dấu vết bằng bộ nhận Langfuse giả. Giữ model yêu cầu, model phản hồi đã lọc và tham số hữu hạn. Không xuất nội dung. Kiểm truyền biến qua Compose và quay về cấu hình cũ.
4. Kiểm đỏ rồi xanh, hồi quy, giao diện và CI. Không đổi prompt, schema, mặc định, billing hay cấu hình đang chạy. Dùng dữ liệu tự soạn, HTTP giả, một lần mỗi trường hợp, không có yêu cầu trả phí. Điều kiện đạt kỹ thuật là mọi assertion đúng, không gửi nhầm bước hay vượt giới hạn.
5. Trước khi kết luận chất lượng, cần #409, #367 và nghiệm thu #353. Đo riêng hai nhóm thời lượng theo #355 trên cùng SHA, trace thật, đối chiếu mốc, thoại và thời lượng khi tiếp tục. Chưa bật cấu hình mới trên Staging.
