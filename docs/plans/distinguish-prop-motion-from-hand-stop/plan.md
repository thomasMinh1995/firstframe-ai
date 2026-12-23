# Phân biệt vật bị kẹt với lúc nhân vật dừng tay

- Loại fix, nằm trong [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725). Nhánh `fix/distinguish-prop-motion-from-hand-stop`, base `dev` tại `0250f46e4fb3042d71d1608e776747454fca9392`. [Mẫu PR](pr-1-body.md). Dự toán 210–420 dòng thêm và xóa, gồm kiểm thử và kế hoạch.
- Kiểm mới trên VM cho thấy bộ đếm hiểu đúng hai lần kéo nhưng lại lấy lần dừng của vật làm mốc dừng tay. Tách sửa lỗi này thành PR độc lập với #729 và #745. Dùng chung cách nhận hành động ở [bước kiểm trước Writer](../validate-outline-cuts-before-writer/plan.md) và khi viết. Giữ nguyên prompt, thứ tự, số lần thử và cảnh đã chốt.

## Các bước và điều kiện đạt

1. Từ backend sạch chạy `python -B -m pytest -q tests/test_slider_and_hand_stop.py`. Tái hiện dàn cảnh bị bác nhầm khi bộ phận của khóa ngừng dịch chuyển trước khi người kéo thử tiếp. Bản thiếu điểm dừng của người phải trượt, cả khi chỉ có một nhân vật.
2. Phân biệt chủ thể của hành động “dừng lại”. Chỉ bỏ qua khi chính bộ phận của khóa làm chủ ngữ. Vẫn chặn khi người dừng sớm, lặp, thiếu lượt kéo hoặc làm thêm sau mốc. Kiểm cả trường hợp cùng câu có hai chủ thể và chữ Unicode dạng tách dấu.
3. Kiểm lại bằng cùng bộ test và phát lại hai bản cũ. Chạy pytest liên quan rồi toàn backend, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` tại frontend và Chrome 320/390 px. Đối chiếu diff toàn PR, bình luận và CI ở đúng SHA.
4. Thử ghép riêng trên VM staging. Chạy mới sáu brief theo [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md), giữ riêng hai ca kiểm cuối. So lời, thứ tự, điểm dừng, thời lượng, bản in và trace Langfuse. Không góp ý thủ công, giữ Gemini Developer tắt billing. Ghi kết quả phát lại riêng với lượt sinh mới.

## Bổ sung khi phát hiện lặp trong bản in

Bản sinh mới còn lặp lời ở cảnh hai khi một nhân vật vừa cử động vừa nói. Dàn cảnh kể đúng một lượt bằng “nói rằng” và “đáp lại rằng”. Writer thêm hai câu rồi in nguyên lời lần nữa trong khối hành động. Vẫn ở #725, cùng chỗ phân loại hành động trong bộ dựng cảnh. Phần này làm việc độc lập với khả năng đọc lời sau dấu phẩy của #729.

1. Thêm `tests/test_reported_exchange.py`. Chạy riêng trên dev, tái hiện lời lặp, đối chứng với câu tường thuật thuần, nhầm người, phủ định, việc đã làm, thiếu nửa lượt, trao đổi sau lúc nhấc và mốc cuối. Lưu lỗi trước khi sửa.
2. Tách phần lời trực tiếp có đủ căn cứ khỏi hành động ở đúng vị trí của người nói. Giữ động tác nhìn, gật, thao tác sau trao đổi và mốc dừng. Dùng lại bước kiểm vai và thỏa thuận trước khi nhấc. Không suy diễn câu tường thuật thành lời hay âm thầm xóa hành động.
3. Chạy lại hai tệp, các ca dàn cảnh và Writer, cả bộ kiểm và phát lại bản đã lưu. Trước khi chấm lời, so cả khối hành động với thoại trong PDF.

### Kiểm tra khi lời kể chưa đủ căn cứ để chuyển thành thoại

Đối chiếu luôn những từ đã được nói trong khối kể với thoại tùy chọn của Writer. Nếu trùng toàn câu chỉ giữ bản có trong nguồn, kể cả khi khác dấu kết câu. Kiểm riêng lời chưa nói, lời mới, chủ thể khác đứng sau dấu phẩy và mốc bị lặp trong một câu. Dùng lại hai tệp thử trên dev sạch.

## Kiểm chứng lỗi với dữ liệu đã lưu

- Dùng cả hai tệp trong một lượt `python -B -m pytest -q tests/test_slider_and_hand_stop.py tests/test_reported_exchange.py`. Ở `0250f46` có 33 bài trượt và 25 đạt. Bản sửa qua 58/58. Các biến thể trái vai sau dấu phẩy vẫn bị chặn. Khi không đủ căn cứ chuyển lời kể thành thoại, giữ nguyên lời kể và loại câu tùy chọn trùng cả nội dung, kể cả khi chỉ thêm tiểu từ cuối.
- Trên hai dàn cảnh có vật kẹt, vẫn đếm hai lượt kéo. Trước sửa ghi nhận câu 3 và 6 là hai mốc dừng tay. Sau sửa chỉ nhận câu 6. Với cảnh phối hợp, phát lại giữ từng cử chỉ trước lời của người đó rồi mới nâng. Bản dựng dùng lại dữ liệu cũ, bỏ trường thoại mà hợp đồng mới không yêu cầu. Mỗi câu từ hai lần còn một và khối kết giữ nguyên.
- Đối chiếu phần giao nhau với #729 và #745 bằng cây Git ghép riêng. Trong 120 cảnh cũ, thay đổi năm kết quả bác nhầm ở hai nhiệm vụ. Việc tách lời làm thay đổi hai khối thoại ở một cảnh khác. Chưa dùng phát lại làm điểm PDF. Chi tiết bản sinh mới, lệnh đã chạy và SHA lưu ở PR cùng hồ sơ nghiệm thu.

## Lượt 6 và kiểm lại trên dev `9054eda0b997e7571e7bd723177ce665f7e52e10`

[PR #757](https://github.com/thomasMinh1995/firstframe-ai/pull/757) ở `b10389c` qua 58 bài hồi quy, 924 bài liên quan và [CI](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51255699403). Giữ giới hạn 499 dòng gồm cả kế hoạch. Bổ sung trong phạm vi phân biệt chủ thể trước điểm cắt và lời lặp của #725.

1. Chuyển cả kiểm tra và mã loại lời đề nghị lấy đồ đã cầm từ #729 sang PR này để kiểm độc lập với các lượt thoại khác. Kiểm cả vật thứ hai, từ chỉ loại, vật khác, sai vai, câu phủ định và yêu cầu. Câu đề nghị chỉ bị loại khi người nhận vừa cầm đúng vật đó.
2. Trước khi đề nghị viết lại, nhận diện cử chỉ cúi của đúng người rồi người đó đặt vật đúng trạng thái như tác giả chốt. Giữ cử chỉ trước điểm dừng. Không thay người, xóa hành động chen ngang hay phần sau mốc. Kiểm cả lần đầu và lần tự sửa. Với hành động dịch sau nhấc, chỉ nối đại từ với đúng vật trong cùng thao tác, giữ kiểm thứ tự dấu hiệu ánh sáng.
3. Từ backend chạy `python -B -m pytest -q tests/test_slider_and_hand_stop.py tests/test_reported_exchange.py tests/test_action_before_stop.py` trên dev sạch, trên đầu PR rồi sau sửa. Phát lại cả dữ liệu gốc và đối chứng sai vai, sai thứ tự, thiếu mốc, lặp mốc, kể thêm sau điểm cắt. Chạy lại các bộ kiểm ở trên rồi mới nghiệm thu sáu ca mới trên VM. Không sửa dữ liệu chuẩn.
4. Phát lại lượt 6 phát hiện một động tác đặt kết thúc trước mốc chạm khi vùng được nêu trước mặt đỡ. So cùng vật, cùng vùng và cùng mặt đỡ ở cả hai trật tự. Kiểm lần đầu và khi tự sửa chỉ còn một tiếp xúc ở cuối. Giữ nguyên nếu khác đồ vật, khác vị trí, mới dự tính hoặc câu chưa đủ căn cứ.
