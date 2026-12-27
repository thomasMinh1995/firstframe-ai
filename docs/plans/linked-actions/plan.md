# Kiểm chuyển vật, quan sát và điểm kết trong câu ghép

Refs #725

Một PR `fix/verify-linked-actions` vào `dev` từ `6b27c35021d42605dfe4fb358b53a668ffe63534`, dự kiến 155–280 dòng, tiếp nối #834.

1. Dùng lại thông tin người, vật và động tác của cùng câu. Chỉ nối đại từ với vật đủ căn cứ. Chặn khi có vật cạnh tranh, sai người, sai hướng, lặp hoặc đảo thứ tự.
2. Xét vế quan sát sau động tác phụ, giữ đúng chủ thể, người được nhìn và thứ tự. Xét đích đến trong vế chuyển động, không suy đoán từ đồ vật hoặc nguồn sáng ở vế khác.
3. Nhận mốc kết nguyên văn ở vế cuối nếu có hành động thực phía trước. Chặn phủ định, dự định, câu hỏi, nhắc lại và hành động tiếp theo.

Kiểm đỏ trên nền với ví dụ độc lập, kiểm xanh và hồi quy theo thân PR. Giữ nguyên model, prompt, schema và số lần tự sửa. Tách ca kín khỏi dữ liệu phát triển.
Đối chứng #704 đạt 44/44. Mục tiêu #813 chặn nhầm ≤2/9 và bỏ lọt ≤1/4. Mục tiêu #827 chặn nhầm 0/8, lọt 0/3, B đạt 2/2. Tách riêng hai cảnh chưa rõ.
Phát lại từng chuỗi đến khi bước hoặc mã băm đầu vào, prompt, schema thay đổi. Báo phần còn thiếu. Không dùng lại phản hồi khi yêu cầu đã đổi.

Review và kiểm CI trước khi squash. Chốt bằng chứng ngoại tuyến sau khi Staging và HTTPS xanh trên đúng SHA. Theo chỉ dẫn người dùng không sinh lô mới, không suy ra điểm v1 toàn trình, giữ #725 mở.
