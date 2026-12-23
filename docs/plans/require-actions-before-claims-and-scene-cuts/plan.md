# Giữ thứ tự thao tác trước lời xác nhận và điểm dừng

Sửa lỗi cho [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725) từ `origin/dev` tại `ad101f858a8c2a8a0bab3301506ca481e2c7c19c`. Nhánh `fix/require-actions-before-claims-and-scene-cuts` độc lập, đích `dev`. Ước lượng 340–480 dòng gồm mã, kiểm thử, kế hoạch và [mẫu PR](pr-1-body.md).

Lần sinh mới trên staging cho thấy một lời thoại tùy chọn khẳng định đã xử lý xong trước khi hai người thử. Dàn cảnh cho thao tác đúng thứ tự. Phản hồi gốc của Writer, lời được chọn và PDF đều cho thấy cùng một lỗi. Giữ bản chạy làm đối chứng, không sửa dữ liệu để chấm lại.

Lượt 10 còn cho thấy hai sai lệch cùng loại ở dàn cảnh. Lời kể bị động đã đặt vật cạnh một điểm mốc rồi đặt lại. Ở cảnh kế, bộ kiểm từ chối một thao tác đặt hợp lệ vì dùng tên thay cho cách xưng hô. Tách riêng phần nhấc, đặt, buông và toàn bộ phép thử đó từ #729 vào đây để xử lý cả hai chiều. Hai nhánh độc lập trên dev. Không đưa ra quyết định về vai vế chỉ dựa vào tuổi hay tên.

1. Trước khi sửa dàn cảnh, đối chiếu cùng bộ test trên dev và phiên bản #729 ban đầu. Kiểm thiếu hành động đặt sau khi nhấc, đổi người đặt, đổi người nhận, đặt trước lúc nhấc cuối, thêm việc sau mốc và lặp lại một lần đặt đã diễn ra. Chỉ nhận tên thay cho quan hệ gia đình được brief xác nhận. Giữ hỗ trợ cả hai người cùng nhấc vật.
2. Chạy kiểm thử mới trong checkout sạch với SQLite tạm trên mã nền. Dựng tình huống độc lập có vật bị vướng, chuẩn bị, thử và cắt. Kiểm câu xác nhận quá sớm, câu hỏi, lời mời, dự định, lời nhớ lại, hiệu quả đã nhìn thấy và lời được tác giả khóa.
3. Khi ghép cảnh, chỉ loại lời tùy chọn báo trước kết quả có căn cứ trong các hành động phía sau. Không để lại một câu đáp lẻ, tăng số lần gọi, sửa thoại nguồn, dịch chuyển điểm dừng hoặc xóa một lời hợp lệ ở vị trí khác. Không ràng buộc tên, dự án hay đề kiểm.
4. Chạy cùng kỳ vọng trên mã đã sửa, nhóm liên quan, frontend và Chrome 320/390. So diff với `origin/dev`, tự rà nhánh, CI theo SHA. Phát lại phản hồi đã lưu trên cùng đầu vào, kiểm trạng thái trước và sau lọc, đối chiếu thứ tự, số câu và điểm cắt.
5. Kiểm bản ghép trên VM staging bằng sáu brief tách biệt, dàn cảnh mới, không góp ý tay. Giữ Gemini Developer không gắn billing. Đối chiếu trace Langfuse, chấm [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md) theo bước, thời lượng và bản in. Tách lỗi kỹ thuật và mốc chưa đủ bằng chứng. Không đưa nội dung ca kiểm cuối hoặc thông tin đăng nhập vào Git.

### Sau lượt 11 · #772
Giữ nhánh và base `dev` ở `ad101f8`. Dự toán thêm 45–64 dòng từ `85a4885`. Chạy `python -B -m pytest -q tests/test_placement_before_release.py tests/test_result_dialogue_order.py` trước và sau sửa. Tái hiện lần đặt trùng khi người làm và trạng thái tay nằm ở hai câu. Chỉ thay đúng lần đặt của đúng người, giữ phần chuẩn bị, không cắt sai đối tượng. Với điểm buông tay có vật xác định, chặn khi câu kết không chứng minh được vật đã rời tay. Kiểm từng cảnh độc lập trước Writer rồi chạy lại bộ hồi quy và sáu ca staging.
