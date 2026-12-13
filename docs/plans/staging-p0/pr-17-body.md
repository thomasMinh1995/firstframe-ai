Closes #353

## Báo cáo nháp · Chưa đủ điều kiện nghiệm thu

- `evaluation/benchmark-family-films-on-staging` → `dev` ở `a9b0148e5b3e50bae71145ae366fbd8da5283960`. [Báo cáo và ảnh chụp](https://github.com/thomasMinh1995/firstframe-ai/blob/evaluation/benchmark-family-films-on-staging/docs/evaluations/staging-family-films-2026-12-13.md) · [Deploy](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49069151327/job/150938723207).
- 209 dòng thêm và xóa, dự toán 335. RED/GREEN N/A vì chỉ bổ sung biên bản và bằng chứng. Không thay đổi prompt, model, kiểm tra hoặc cấu hình dịch vụ. Giữ nguyên billing tắt.
- Đã kiểm hai checksum, dùng sáu dự án có SQLite riêng trong backend staging, không góp ý thủ công. Tách lượt UI ở [#384](https://github.com/thomasMinh1995/firstframe-ai/pull/384) và các lượt bổ sung. A/B dùng để hồi quy, theo dõi bộ kiểm độc lập ở #367.

## Kết quả lượt chuẩn

- Khớp 34/34 yêu cầu, 28/28 phản hồi có dữ liệu và 10/10 bản trung gian dàn cảnh với 84 quan sát Langfuse. Ghi riêng độ trễ, token, giá tham khảo và các bước chưa xác minh. Cả sáu trace có HTTP 503. Không ghi nhận 400, ca từng bị 400 dừng trước Writer cảnh 2 trong lượt chuẩn.
- 1/6 PDF, 13/13 khối khớp. A/B đạt 5/5 điểm dừng ở Story Plan và xác minh được 2/5 tại từng bước dàn cảnh áp dụng, Writer và PDF. Ba điểm còn lại chưa có bản để chấm. B giữ hai điểm cắt nhưng sai hướng và thứ tự từ dàn cảnh. Cả sáu ca chưa xác nhận được ca nào đúng mọi mốc.
- Phiếu metric v1 tách các phần dở dang. Chỉ B có toàn bản, thời lượng ước tính 37–60 giây so với 120–180 giây. Dữ liệu gốc và đáp án A/B được giữ ngoài Git.

## Thử lại và kiểm tra

- Giữ riêng 5 + 5 + 4 lượt bổ sung. Hai lượt có đủ PDF và liên kết phiên bản. Một PDF khác khớp toàn bộ khối nhưng thiếu bằng chứng phiên bản sau khi tiếp tục từ bước làm rõ. Đã kiểm lại bộ thu ngoại tuyến, không sửa dữ liệu thiếu.
- Writer cảnh 2 của *Bát canh để phần* đã trả HTTP 200. A có đủ 6 phản hồi HTTP 200 nhưng bị chặn hai lần ở dàn cảnh. Bản tự sửa còn thiếu hành động ở cảnh 1, cách diễn đạt tương đương ở cảnh 2 bị chặn, cảnh 3 được bảo toàn. Chưa có Writer cảnh 3.
- Tính cả lượt chuẩn, đối chiếu 101/101 yêu cầu với 249 quan sát. Phát lại ngoại tuyến và kiểm lại 20 phiếu qua CLI v1. Không dùng lượt sau để bù lượt trước. Chưa có thời lượng bấm giờ của diễn viên.
- Backend 1315 đạt, 1 bỏ qua theo hợp đồng lịch sử. Frontend 37 bộ, mobile 48/48. Kiểm kiểu, lint, build, liên kết, ảnh và `git diff --check` đạt.
- **Giữ nháp.** Chưa có 6/6 PDF khớp và 5/5 điểm cắt A/B ở các bước bắt buộc. Còn thiếu toàn bản của *Chiếc cúc áo* và A để chấm nội dung. Không merge hoặc đóng #353 khi các điều kiện này chưa đạt.
