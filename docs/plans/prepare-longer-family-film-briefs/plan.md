# #409 · Có nên đổi thời lượng mặc định cho phim gia đình?

Theo [#353](https://github.com/thomasMinh1995/firstframe-ai/issues/353) và [#409](https://github.com/thomasMinh1995/firstframe-ai/issues/409). Dùng [phiếu v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md). Khóa tiêu chí trước phép đo. Giữ bảng v1 riêng trên sáu ca hồi quy.

## 11 · Chuẩn bị dữ liệu sau #357

[PR 1](pr-1-body.md) · Refs #409 · `docs/prepare-longer-family-film-briefs` → `dev` từ `21aadc298c0e38a03fb3e9905337a6b4729d2d8c`. Dự toán 320–485 dòng gồm dữ liệu và kiểm thử ngoại tuyến.

1. Giữ nguyên dữ liệu gốc. Tạo [bốn brief phát triển](../../../demo/evaluations/family-film-duration-v1/README.md), hai cặp đối chứng cùng chuyện và quyền mở rộng riêng. Không đọc bộ #367.
2. Kiểm ID, checksum, trường đưa vào ứng dụng, mục tiêu 300–420 giây, cảnh, mốc, trạng thái nối và phần tự do. Giữ hai câu kết. Tác giả đã duyệt riêng hộp cơm và chọn màu chỉ ngày 27/12/2026. Kiểm chỉ hai bản mở rộng đổi trạng thái và phiên bản, từ chối thay đổi ngoài bản duyệt.
3. Chỉ cho phép phiếu mới dùng đúng nguồn đã khóa của đợt này. Kiểm đỏ khi bộ chấm từ chối nguồn mới, xanh khi nhận đúng và từ chối đổi nguồn. Dữ liệu mới không can thiệp cách tính điểm, prompt hay mặc định. Không gọi model cho PR 1.

## 14–15 · So sánh và kết luận

[PR 2](pr-2-body.md) · `docs/compare-family-film-duration-cohorts` → `dev`. Dự toán 180–420 dòng. Sau khi PR 1 squash, khóa SHA nền thực tế, xác nhận #367 đã niêm phong bằng biên nhận và #353 đã hồi quy trên đúng cấu hình. Không mở hai mẫu độc lập. Giữ Refs #409 nếu thiếu nghiệm thu.

- Khóa SHA ảnh, provider, model thực, tham số, prompt, schema, bộ kiểm, manifest và metric. Dùng Gemini Developer miễn phí, một model, không đặt biến theo bước. Mỗi đầu vào một nháp mới, không sửa tay. Dùng lại sáu kết quả #353 khi trùng toàn bộ điều kiện và đầu vào. Dự phòng 16 lượt mỗi ca theo hạn mức hiện hành, tối đa 192 lượt cho 12 đầu vào, tối đa 786.432 token ra. Kiểm quyền, billing tắt, quota, giới hạn thời gian và token trước khi chạy. Thiếu hạn mức thì chưa mở lô.
- So riêng từng cặp cùng chuyện chỉ đổi thời lượng. Tiếp đến so bản mở rộng với bản chỉ đổi thời lượng ở cùng 5–7 phút. Hai chuyện mới chỉ cho biết khả năng hoàn tất. Hai bản đối chứng phụ không làm tăng số chuyện độc lập. Đừng cộng lượt thử lại thành mẫu mới.
- Lưu lần đầu, mọi lần sửa tự động, mã nháp, trace, checkpoint, phiên bản đã chọn, hash PDF và lỗi theo bước. Giữ riêng 400, 429, 503, trường hợp yêu cầu chưa rõ và lỗi nội dung. Dừng khi không xác minh được cấu hình, trace hoặc hạn mức. Không tự gửi lại. Ghi số cuộc gọi, token vào/ra, độ trễ, chi phí kèm đơn vị hoặc chưa đo.
- Đọc mốc trước ở từng tầng từ Story Plan đến PDF theo v1.1. Ghi cảnh, khối, trích dẫn và trang, người làm, thứ tự, điểm dừng, trạng thái nối, phần vượt quyền và bước sai đầu tiên. Ghi lựa chọn và hệ quả, mở–thân–kết, quan hệ, đối đáp hay khoảng lặng. Đo đọc diễn trọn cảnh cả cử chỉ, không cộng trùng. Ước tính hoặc chỉ giao biên chưa xác minh đủ thời lượng. Báo mẫu số theo nhóm gồm cả ca bị chặn.
- Chỉ đề xuất thử mặc định dài hơn khi cả hai cặp chỉ đổi thời lượng đều cải thiện ít nhất một tiêu chí kể chuyện có dẫn chứng, không tiêu chí nào giảm, cả bốn chuyện dài hoàn tất đúng bản chọn, qua hết mốc và đọc diễn trong khoảng. Không giảm tỉ lệ hoàn tất trên cặp, không vượt ngân sách đã duyệt. Nếu thiếu bằng chứng, vượt chi phí, kết quả trái chiều hay chỉ tốt lên sau thêm tình tiết, giữ mặc định. Đây là đo thăm dò, không tự phát hành.
