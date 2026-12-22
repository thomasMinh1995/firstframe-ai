# Từ hoạt động mở đầu đến điểm dừng trong phim 2–3 phút

Nền ban đầu [dev 6d6f315](https://github.com/thomasMinh1995/firstframe-ai/commit/6d6f3157b302416c2657e5f4a6a31752f7895167). [#656](https://github.com/thomasMinh1995/firstframe-ai/pull/656) đã squash sau 4/4 CI ở 46933ca. Main 180612a giữ nguyên. Không đổi billing hoặc đẩy nội dung ca kiểm cuối lên Git.

Mục tiêu là 58/58 mốc, trong đó 13/13 cảnh cắt đúng, cả 6 phim đạt 120–180 giây theo [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md) và phép ước lượng sau lọc hiện hành. Đo độ phủ API và mức kiểm chứng riêng. Khi thiếu bản hoặc thiếu thời lượng, ghi phần chưa đạt. Không thay mốc, lấy số chữ làm điểm chất lượng hoặc tính thêm giây không có hành động.

## Thứ tự và cách nghiệm thu

### P0.1 · [#657](https://github.com/thomasMinh1995/firstframe-ai/issues/657) · Khôi phục hoạt động đang diễn ra ở mở cảnh từ brief đến dàn cảnh

`fix/preserve-opening-activity-before-writer` → `dev` · Dự toán +323/−10 dòng · [Thân PR](pr-1-body.md).

Khi câu mở xác định rõ nhân vật đang làm gì, giữ việc đó trong Story Plan và hiện thực hóa ở đầu cảnh. Ngăn dàn cảnh chỉ giữ tên người và đạo cụ đi tiếp. Không suy diễn ý định thành hành động, không sửa ngầm khung đã lưu. Liên quan #356 và #353. Kiểm ca mất trạng thái vào, phủ định, sai người, ngữ cảnh mơ hồ và giới hạn cảnh. Giữ nguyên điểm dừng và tách ca kiểm cuối ra khỏi Git.

Từ backend, chạy `python -B -m pytest -q tests/test_opening_activity.py` trên nền trước khi sửa. Kỳ vọng đỏ khi bỏ sót việc đang làm hoặc chấp nhận sai người. Xanh khi đúng cả ca dương và phản ví dụ, không lùi yêu cầu gốc.

### P0.2 · [#658](https://github.com/thomasMinh1995/firstframe-ai/issues/658) · Giữ lời xác nhận đúng người cho thao tác đang diễn ra

`fix/keep-dialogue-on-ongoing-action` → `dev` · Dự toán +236/−10 dòng · [Thân PR](pr-2-body.md).

Trong 10 lượt Flash-Lite bị loại, 7 lượt vướng đối chiếu với việc tiếp theo. Tách xác nhận việc người nghe đang làm khỏi lời đề nghị làm lại việc đã xong. Liên quan #319. Có kiểm thử nhận lời xác nhận đúng vai sau khối giữ vật và từ chối thoại sai người, sai việc, sai thứ tự, sau khi buông hoặc cảnh im lặng. Không sửa câu kết đã khóa.

Từ backend, chạy `python -B -m pytest -q tests/test_dialogue_confirmation.py` trên nền trước khi sửa. Kỳ vọng đỏ khi lời xác nhận mất dù việc vẫn diễn ra. Xanh khi đúng cả ca dương và phản ví dụ, không lùi yêu cầu gốc.

### P0.3 · [#659](https://github.com/thomasMinh1995/firstframe-ai/issues/659) · Loại hành động lặp trong phần dẫn trước mỗi mốc Writer

`fix/prevent-repeated-actions-in-writer-leads` → `dev` · Dự toán +240/−10 dòng · [Thân PR](pr-3-body.md).

Phần diễn bổ sung từng chép lại hành động đã duyệt, kể cả điểm cắt. Yêu cầu Writer chỉ bổ sung diễn xuất mới và kiểm lại lúc ghép. Giữ lời đã chốt và quyền im lặng. Liên quan #297. Giữ từng lần thử do tác giả yêu cầu. Bỏ câu trùng mà vẫn giữ phản ứng hợp lệ trong cùng phần dẫn. Kiểm đúng vai, đạo cụ, trình tự và không kể sau mốc.

Từ backend, chạy `python -B -m pytest -q tests/test_lead_in_repetition.py` trên nền trước khi sửa. Kỳ vọng đỏ khi câu dẫn nhắc lại động tác hoặc chèn thêm mốc. Xanh khi đúng cả ca dương và phản ví dụ, không lùi yêu cầu gốc.

### P0.4 · [#660](https://github.com/thomasMinh1995/firstframe-ai/issues/660) · Phát triển phần thân của cảnh theo thời lượng thực sau lọc

`fix/develop-timed-scenes-before-locked-cut` → `dev` · Dự toán +438/−10 dòng · [Thân PR](pr-4-body.md).

Các kịch bản Flash-Lite từ #656 chỉ còn 42–87 giây. Giữ diễn xuất hợp lệ, phát triển theo nhân quả trước điểm cắt và kiểm lại giây theo nội dung thực. Liên quan #297 và #351. Ưu tiên đúng mốc và 120–180 giây cho brief 2–3 phút. Không kéo dài mốc, nhân bản câu, đổi thước đo, cộng khoảng nghỉ giả hay đặt số câu thoại. Không tự thêm tình tiết trái ý tác giả. Báo riêng ca thiếu chất liệu.

Từ backend, chạy `python -B -m pytest -q tests/test_timed_scene_development.py` trên nền trước khi sửa. Kỳ vọng đỏ khi bản ngắn mất phần diễn đúng trước mốc hoặc hết chỗ cho tương tác. Xanh khi đúng cả ca dương và phản ví dụ, không lùi yêu cầu gốc.

### P0.5 · [#661](https://github.com/thomasMinh1995/firstframe-ai/issues/661) · Chấm lại Writer sau sửa và đối chiếu các trace Flash còn thiếu

`docs/verify-writer-cuts-and-duration` → `dev` · Dự toán +318/−10 dòng · [Thân PR](pr-5-body.md).

Tiếp #655 sau bốn sửa đổi. Kiểm 14 phản hồi hợp lệ cũ trên đúng đầu vào, tách phép đo với đề bài và prompt mới. Đối chiếu Langfuse và bổ sung các cảnh Flash chưa có dữ liệu khi quota cho phép. Liên quan #353, #355. Báo số mốc trên 58, điểm dừng trên 13, bốn trục v1, thời lượng trước và sau trên 6 ca, độ phủ và bước sai sớm nhất. Chỉ Gemini Developer không gắn billing. Giữ ca kín và chứng từ ở khu QA. Không tự gửi lại kết quả không rõ.

Từ backend, chạy `python -B -m pytest -q tests/test_writer_replay_comparison.py` trên nền trước khi sửa. Kỳ vọng đỏ khi chưa đối chiếu được cùng biên nhận khi prompt thay đổi. Xanh khi đúng cả ca dương và phản ví dụ, không lùi yêu cầu gốc.

## Quy trình

1. Thực hiện P0.1, P0.2 và P0.3 theo thứ tự. Các thay đổi độc lập ở đầu vào, điều kiện thoại và phần dẫn. P0.4 dùng mốc đã khóa và kết quả đánh giá khối sau lọc. P0.5 đối chiếu từng thay đổi và đo bản kết hợp. Mỗi PR tách từ origin/dev, chỉ tạo nhánh phụ thuộc khi PR tiền nhiệm đã squash. Với PR đang nháp, chỉ dùng bản lắp thử cục bộ cho đánh giá tổng hợp, không coi là dev.
2. Dùng fixture và SQLite tạm, vô hiệu hóa dotenv, chạy test tập trung rồi toàn backend. Frontend dùng lockfile, typecheck, lint, test, build, diff và suite browser 320/390. Giữ từng PR dưới 500 dòng, đối chiếu SHA, diff Github và CI.
3. Kiểm từng cảnh theo thứ tự người, việc, đạo cụ và kết. So trước, sau lọc và thay đổi của phần diễn. Tách phát lại từ 14 phản hồi đã có, hiệu chỉnh nguồn trước Writer và lượt sinh mới. Không bỏ qua hash, không gộp lỗi API thành trượt mốc nội dung.
4. Pilot Chiếc khóa kéo và Chiếc cúc áo rồi mở rộng. Kiểm billing trước, trong và sau đợt gọi Gemini Developer. Giữ nguyên model và cấu hình khi bù ca Flash từ #656, không gửi lại khi chưa rõ trạng thái. Không chuyển sang Vertex. Đánh giá ẩn nhãn, đối chiếu metadata Langfuse, không suy ra PDF hay kết quả toàn luồng từ phát lại.
5. Hoàn tác theo từng PR, giữ nguyên nội dung do tác giả lưu. Các bước kiểm sau phát hành chỉ chạy trên dữ liệu QA riêng.

## Nhật ký

- P0.1 bắt đầu từ `6d6f3157b302416c2657e5f4a6a31752f7895167`. Môi trường QA local độc lập. Đã xác minh đích project store và cấu hình các fixture tạm.

## Kiểm thêm lời đếm nhịp khi hai người cùng giữ vật

**Fix tiếp P0.2 [#658](https://github.com/thomasMinh1995/firstframe-ai/issues/658) từ đối chứng P0.5 [#661](https://github.com/thomasMinh1995/firstframe-ai/issues/661).** Hai PR ban đầu đã vào `dev`. Nền kiểm lần này là `cca162f1aa9076141d5874810c982bf1304f4df9`. [PR bổ sung](pr-6-body.md) dùng `fix/distinguish-counting-from-family-address` → `dev`, dự toán +145/−8 dòng.

Ở cảnh cần trao đổi trước khi cùng nhấc vật, bộ kiểm xưng hô đọc “ba” trong “đếm một hai ba” như người bố. Câu mở biến mất, lượt xác nhận hợp lệ mất chỗ đứng và Writer từ chối cả cảnh. Giữ nguyên văn thoại, vai, thứ tự, trạng thái trước khi nhấc và điểm buông tay. Không thay prompt, schema, model, timeout hoặc quy tắc chấm.

1. Từ `backend`, chạy `python -B -m pytest -q tests/test_scene_dialogue_timing.py -k counted` trên mã nền. Kỳ vọng đỏ khi cả hai câu đúng vị trí vẫn bị loại. Giữ ca âm cho đổi xưng hô, đảo lượt, sai thời điểm và chen lời sau mốc.
2. Nhận đúng chuỗi đếm tường minh trong lúc kiểm vai. Chạy lại cùng lệnh. Hai câu phải đứng trước lần nhấc, giữ nguyên điểm cắt. Tên gọi sai ở cùng câu hoặc câu khác vẫn phải trượt.
3. Phát lại ngoại tuyến đúng phản hồi đã đối chiếu trace. Đọc từng mốc trước và sau lọc bằng metric v1, tách trường hợp không có đầu ra. Kiểm lại 13 cảnh nối và dẫn chứng PDF cũ. Những lần gọi lỗi không có điểm nội dung. Giữ riêng chứng từ và hai ca kín.
4. Kiểm SQLite tạm, tắt dotenv, chạy backend, frontend, trình duyệt 320/390, rà diff và CI. Chỉ mở PR nháp. Không tự merge, không đổi billing.

### Kết quả kiểm riêng lời đếm

- Trên `cca162f`, 5/18 ca mới trượt. Cả ba cách viết lời đếm đều làm mất cặp thoại, hai phép kiểm trực tiếp báo nhầm vai. Sau sửa, 18/18 đạt. Giữ các phản ví dụ về cách gọi, thứ tự và vị trí lời. 444 kiểm thử liên quan đạt.
- Phát lại nguyên phản hồi Flash đã đối chiếu Langfuse. Hai câu được giữ trước khi nhấc, cả hai buông tay là khối cuối. [Phiếu tóm tắt](results.md#kiểm-hồi-quy-sau-khi-các-pr-vào-dev) tách kết quả mốc khỏi thiếu thời lượng. Dữ liệu riêng gồm dẫn chứng theo khối, trạng thái Writer, hash và biên nhận.
- Backend có 5.590 ca đạt, một ca lịch sử bỏ qua, bảy cảnh báo Pydantic. Frontend đạt typecheck, lint, 49 bộ kiểm thử và build. Trình duyệt qua 56/56 ca ở 320 và 390 px. Không thay giao diện. Dùng SQLite mới và tắt tự nạp dotenv.
- Kiểm bản sửa trên cả 13 cảnh nối, 14 phản hồi cũ và các PDF đã có. Giữ nguyên kết quả trước đó. Không dùng thêm lượt Gemini khi phát lại.
