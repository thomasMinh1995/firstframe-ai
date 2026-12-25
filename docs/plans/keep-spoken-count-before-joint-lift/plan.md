# Giữ hiệu lệnh sau khi hai người đã thống nhất

Refs #725

Nhánh `fix/keep-spoken-count-before-joint-lift` vào `dev`, nền `d6a22cfb620a632cf7c5262dad5a966c5a09cc13`. PR độc lập. Giữ nháp. Không ghi đè lên các cảnh khác, không đổi đề bài, điểm dừng, mô hình hay prompt.

1. Với hai vai đã biết, nhận câu trả lời có đề nghị người còn lại đếm. Đếm thành tiếng là hiệu lệnh cho hành động chung ngay sau đó. Dàn cảnh phải cho thấy lời đề nghị, xác nhận, hiệu lệnh rồi mới nhấc. Kiểm mỗi bước đúng người và đúng thứ tự. Giữ cách hiểu số ba và danh xưng ba theo ngữ cảnh.
2. Chỉ tách lời có người nói rõ, giữ cử chỉ cùng câu chữ. Với lời đáp ngắn sau khi nhìn người nghe rồi gật đầu, kiểm cả dấu phẩy, dấu hai chấm và cách viết liền. Giữ đúng người nghe và cách xưng hô. Chỉ gật đầu hoặc định đáp chưa đủ. Chuyển qua Writer một lần, không mời viết thêm một lượt. Chặn nếu thiếu nhịp đếm đã hẹn, nhầm người, đếm lặp hoặc ra hiệu sau khi nhấc. Không dùng một lời thống nhất thay cho hành động. Giữ các trao đổi khác và trường hợp người dùng yêu cầu im lặng.
3. Từ backend cách ly, tắt dotenv, chạy `python -B -m pytest -p no:cacheprovider -q tests/test_spoken_lift_count.py`. Đỏ trước khi sửa, xanh sau sửa. Kiểm tiếp các bộ thoại, kiểm dàn cảnh, backend, frontend, Chrome 320 và 390 px và CI. Trần 499 dòng gồm tài liệu. Kiểm tổ hợp ngoài nhánh ở cả hai thứ tự.
4. Phát lại cùng dữ liệu và đối chiếu thứ tự các khối. Trên VM staging cách ly, sáu nháp từ brief v1, không sửa tay, chấm metric v1 qua từng bước và Langfuse, giữ kín hai ca cuối. Dùng chung một lượt cho các PR của #725. Gemini Developer không billing, tối đa 96 yêu cầu, dự tính 40–60 lần và 10–20 phút. Không thay web dev.

Nhận cả phần tách lời dẫn từ PR #729 và các kiểm thử tương ứng vào PR này để rà cùng hiệu lệnh. Hai nhánh được kiểm độc lập và ghép thử theo cả hai thứ tự, không cần đổi base.
