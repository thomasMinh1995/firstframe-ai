# Plan 6 — Thử nới Writer và kiểm toàn luồng

[Danh sách issue](README.md#6-thử-nới-writer-và-nghiệm-thu-lại-từ-brief-đến-pdf) · Phụ thuộc [Plan 5](05-dev-baseline.md)

## Đầu ra

Một phép so sánh trước và sau có thể kiểm lại, hai lượt hồi quy có PDF minh họa trên `dev`, và kết quả trên hai brief kiểm cuối. Bản nới cần cho người đọc thấy phần thân có thêm một chuyển biến cụ thể và giữ đủ các mốc tác giả đã chốt.

## Cách thực hiện

1. Đọc bản chuẩn và xác định thay đổi cần thử ở Writer. Mở quyền đề xuất lời thoại, cử chỉ hoặc khoảng dừng trước điểm cắt khi có tác dụng trong cảnh. Giữ điều đã được tác giả duyệt về người, vật, hành động, thứ tự và điểm dừng. Số câu thoại do brief và diễn tiến quyết định.

   | Ca | Dấu hiệu muốn thấy rõ hơn | Mốc phải qua |
   | --- | --- | --- |
   | *Chiếc khóa kéo* | Khoảnh khắc Mai chủ động cùng ba sửa khóa | Gỡ vải rồi chà nến rồi kéo thử. Va-li còn trong nhà. Cắt ngay sau “Mấy giờ con đi?”. |
   | *Chiếc cúc áo* | Khoảnh khắc Huy để ý và giúp lại bà Lan khi bà khâu | Xỏ chỉ rồi khâu rồi đặt áo lên bàn. Cắt ngay sau “Con có mang áo này theo không?”. |

2. Chạy bản hiện tại và bản nới với cùng brief, bản dàn cảnh đã duyệt, cảnh trước nếu có, model và tham số. Ghi phiên bản Writer thực dùng. Dùng lại đầu ra bản hiện tại khi đầu vào và cấu hình khớp. Lưu cả lượt Writer bị từ chối, lỗi và đầu ra đã lưu trong ứng dụng.
3. Ẩn nhãn bản hiện tại và bản nới, đổi thứ tự đọc giữa các ca. Người đọc chấm cùng metric v1 và ghi khối hoặc nhịp cho thấy cải thiện hay suy giảm. Thử trước trên các ca phát triển. Chốt bản nới rồi mới mở kết quả nền và đánh giá hai brief kiểm cuối.
4. Khi bản nới có trên `dev`, chạy mới *Chiếc khóa kéo* và *Chiếc cúc áo* qua entry point thông thường từ brief đến PDF kèm ảnh. Kiểm các mốc đã duyệt qua từng bản trung gian và gắn lỗi với trace cùng lượt. Đọc PDF để đối chiếu thứ tự cảnh, hành động, câu kết và ảnh với bản Writer đã chấm. Ảnh dàn cảnh và ảnh kịch bản được đọc theo người, đạo cụ và bối cảnh của đúng cảnh nguồn.
5. Đọc diễn thử các bản cuối để kiểm mục tiêu 2–3 phút và ghi khoảng ước lượng. Ghi mọi lệch mới, chất lượng đã cải thiện ở đâu và bằng chứng còn thiếu. Nếu điểm lệch đầu tiên nằm ở bước sớm hơn, ghi đúng công đoạn trước khi chọn thay đổi tiếp theo.

## Nghiệm thu

- Hai ca hồi quy giữ đủ mốc bắt buộc, kể cả trạng thái đạo cụ và câu cuối ở đúng điểm cắt. Đối chiếu kết quả hai ca kiểm cuối với bản chuẩn của chính ca đó bằng cùng phiếu.
- Chọn bản nới khi giữ đủ mốc bắt buộc, người đọc chỉ ra được nhịp cụ thể làm phần thân hoặc câu kết tốt hơn và thời lượng đọc diễn thử phù hợp với mục tiêu 2–3 phút. Báo cáo ghi kết luận cho cả trường hợp tương đương, suy giảm hoặc thiếu bằng chứng.
- Hai PDF kèm ảnh khớp bản được chấm, truy được về lượt chạy tương ứng. Báo cáo có trạng thái thời lượng, kết quả kiểm ảnh và mức xác minh trace ở từng bước.

## Triển khai

- Loại tính năng, issue #319, nhánh `feat/expand-writer-dialogue-before-scene-cut` từ dev sau PR bản chuẩn. Base dev tại `47e163170f8e38a7c4a544edb42e0cbab60f280a`. Dự toán dưới 420 dòng thêm và xóa, gồm test và báo cáo.
- Cảnh ngắn đã chốt nhịp vẫn dùng Writer ghép động tác nguồn. Với cảnh có người đối thoại và brief cho phép, thử một danh sách thoại tùy chọn gắn vào nhịp đã xảy ra. Điểm cắt, người nói câu khóa và hành động được ráp từ nguồn đã duyệt.
- Bản chuẩn *Bát canh để phần* lộ lỗi nhận diện mốc nếu cùng câu có một quy định về nhân vật hoặc nếu mốc hành động cuối không kèm số cảnh. Bổ sung nhận diện cho dàn cảnh có hành động do tác giả chốt, giữ phương án im lặng.
- Kiểm RED/GREEN qua API proposals: lời trước mốc hợp lệ, khóa im lặng và từ chối vị trí sau nhịp cuối. Cảnh cắt bằng động tác vẫn giữ các khối hành động. Chạy suite Writer, PDF, ảnh và mobile 320/390 cùng chuỗi frontend trước PR.
- Đánh giá theo cặp Writer với cả bốn ca phát triển. Gán mã A/B và đổi thứ tự giữa ca. Lưu lựa chọn cùng bằng chứng sau đối chiếu. Chỉ mở kết quả giữ riêng khi đã đóng băng ứng viên. Nếu đủ cổng chất lượng, hợp nhất rồi chạy hồi quy có ảnh trên dev.

## Kết quả thử

- PR bản chuẩn #321 đã squash vào dev `47e1631` từ head `4e1e00c` sau 4/4 check.
- Trên dev, 5 ca test mới đỏ vì thiếu thoại theo vị trí, bỏ khóa điểm cắt hành động hoặc thiếu lượt phối hợp. Hai kiểm tra cũ còn đúng trong nhóm thử. Sau thay đổi, suite backend liên quan qua **146** test và browser mobile qua **46/46** ở 320/390 px. Chuỗi frontend qua typecheck, lint, 37 suite, build và git diff --check.
- Kết quả ghép cặp diễn tiến cho thấy phần thân hai ca hồi quy vẫn chưa đạt qua thoại mới. Ca kiểm cuối A chạm giới hạn ngữ cảnh ở cảnh ba trên cả hai bản. Lưu ứng viên ở PR draft để giữ nguyên dev đã đo. [Báo cáo Writer](../../evaluations/family-short-film-writer-trial-v1.md)

## Sửa tiếp sau lượt nghiệm thu đầu

Tiếp tục issue #319 trên PR #322, nhánh `feat/expand-writer-dialogue-before-scene-cut`, base `dev` tại `47e163170f8e38a7c4a544edb42e0cbab60f280a`. Head ban đầu `8ff20fc962604a34eb90038c9e40527bf4d69f48`. Giữ toàn PR dưới 500 dòng.

1. Dùng điểm cắt do tác giả duyệt để chọn Writer khóa nhịp cho cả cảnh kết bằng hành động và âm thanh. Mỗi yêu cầu chỉ dùng diễn tiến của cảnh mục tiêu và trạng thái kết trước đó. Kiểm cảnh sau chạy đủ hành động riêng và cảnh cuối qua ngân sách ngữ cảnh.
2. Gắn thoại vào việc người nói hoặc người nghe sắp làm. Bỏ lượt thoại chuẩn bị lại một việc đã xong. Hiện lời xin phép và nhịp đồng ý ở đúng vị trí tác giả ghi. Giữ nguyên câu cuối khóa, thứ tự động tác và khả năng chọn im lặng.
3. Thêm kiểm hồi quy ở luồng tạo proposal và chạy RED trên dev cùng head PR ban đầu. Sau sửa chạy GREEN, suite Writer/PDF, chuỗi frontend và browser 320/390 px.
4. Chạy lại sáu ca bằng metric v1 và cùng nguồn duyệt đã lưu để so trước/sau, lưu kết quả Writer và PDF. Hai ca kiểm cuối đã dùng để chẩn đoán đợt sửa này, chấm như hồi quy và giữ nội dung riêng. Kiểm lại trace và đầu ra trung gian từ các lượt nguồn. Ghi phạm vi của lượt sinh mới.
5. Chỉ squash khi sáu ca có đủ cảnh và điểm cắt, diễn tiến và thoại đúng thứ tự, phần thân và câu kết đạt phiếu, thời lượng theo brief có căn cứ, PDF khớp bản chấm, diff được review và cả bốn check xanh trên đúng head.

RED có ba ca trượt trên cả base và head cũ qua `pytest -q tests/test_short_film_ending.py -k 'saved_cut_and_spoken_beats or rewind'`. GREEN bước đầu qua 153 test backend liên quan.

Lượt đầu cho thấy vài câu xin giúp còn chung chung. Lượt tiếp theo dùng chính phần việc người nói sắp làm trong nhịp phối hợp đã duyệt. Thêm một kiểm RED trên bản sửa đầu, rồi chạy GREEN tổng 154 test backend liên quan.

Lượt chạy mới phát hiện thoại chen của Chiếc cúc áo làm sai người khâu dù mốc cuối còn đúng. Kiểm hồi quy mới xác nhận lỗi này. Bản tiếp theo giữ lời người chủ động theo phần việc đã duyệt, kèm một lời đáp nếu phù hợp với nhịp đó. Suite backend liên quan qua 155 test. Kiểm lại Writer và PDF trên các checkpoint dàn cảnh của lượt mới.

Lượt đọc tuần tự vẫn thấy Writer cảnh hai của Chiếc cúc áo timeout. RED xác nhận schema cho phép 194 phương án tại một vị trí thoại. Bản kế giới hạn số phương án theo số nhịp có thoại. GREEN qua 155 test backend liên quan.
