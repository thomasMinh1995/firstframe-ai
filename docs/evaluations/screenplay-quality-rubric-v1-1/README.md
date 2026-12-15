# Phim gia đình · Phiếu v1.1

Khóa ngày 15/12/2026 cho lần sinh mới từ brief gốc. Đây là công cụ đọc ngoại tuyến cho QA. Mô hình, prompt và bộ chặn Writer không dùng đáp án. Khi tiếp tục đúng dàn cảnh đã duyệt, phải giữ cả những chi tiết tác giả đã thêm vào phiên bản ấy.

## 1. Khóa nguồn trước khi đọc

Đối chiếu [manifest v1](../../../demo/evaluations/family-short-film-golden-v1/manifest.json) và [bốn ca công khai](working_set.json). Tệp riêng của QA chứa hai ca hồi quy A/B. Mỗi bảng khóa mã tập dữ liệu và từng ca gồm brief, ràng buộc và toàn bộ mốc v1. [Bộ chấm](../../../backend/scripts/metric_v1_1.py) khóa hai SHA-256 của JSON chuẩn hóa. Giữ cả phiếu gốc, bản đã chấm, tệp trung gian và PDF trong cùng thư mục QA riêng của từng lượt.

Đã rà 6 ý tưởng, 25 ràng buộc, 58 mốc và 13 cặp cho phép/cấm. Mỗi dòng ghi cảnh, nguồn và nội dung. `idea` là ý tưởng gốc, R1 là ràng buộc thứ nhất. Mốc vào, thứ tự hành động và điểm dừng là bắt buộc. `variation` nêu ví dụ được sáng tạo. `exclusion` ghi điều cấm và hệ quả trực tiếp của mốc khóa. Đọc cùng toàn văn brief, kể cả cách xưng hô.

- Hai brief lưu trữ khớp từng trường và SHA-256 trong [bộ gốc](../../../demo/evaluations/family-short-film-golden-v1/cases.json). Ở *Chiếc cúc áo*, brief, Story Plan và đề xuất thô cũ chưa có việc giữ vạt. Dàn cảnh v2 đã duyệt có chi tiết đó ở C2, nguồn `author_input`, `author_confirmed=false`. Writer cũ làm theo. Từ brief mới, kiểm lại mẹ xỏ chỉ, khâu và đặt áo. Thiếu khâu vẫn trượt.
- *Chiếc khóa kéo* cần hai lần kéo con trượt, vải mắc trước khi Mai dừng. Có thể thay đổi lúc khán giả nhận ra vải mắc. Hai brief đầu khóa thời điểm can thiệp của cha mẹ. Đừng bắt buộc khung hình trống người ở đầu cảnh khi brief không yêu cầu. Giữ trạng thái cuối đã khóa.
- *Bát canh để phần* cho phép im lặng. *Chậu húng qua ngưỡng cửa* cho phép đổi vị trí trong vùng ngưỡng, vẫn cần lời thống nhất trước khi nhấc. A/B giữ nguồn và phiếu ở vùng riêng. Không sao chép vào Git hay đầu vào mô hình.

## 2. Phiếu và cách đọc

Dùng Python từ `backend/`, đặt RUN là thư mục QA gồm capture.json, case.json, sheet.json của v1. Đặt AUDIT trỏ tới working_set.json hoặc bảng holdout.json riêng **của bản hiệu chỉnh**. Dùng tên tệp đầu ra mới, tránh ghi đè bản đã khóa.

```sh
python -m scripts.metric_v1 "$RUN/capture.json" "$RUN/case.json" "$RUN/sheet.json" > "$RUN/replay-v1.json"
python -m scripts.metric_v1_1 "$RUN" "$AUDIT" > "$RUN/sheet-v1.1.json"
# Người đọc điền phiếu vừa tạo rồi khóa phiếu trước khi so sánh.
python -m scripts.metric_v1_1 "$RUN" "$AUDIT" "$RUN/sheet-v1.1.json" > "$RUN/score-v1.1.json"
```

1. So kết quả v1 với score.json theo nội dung JSON. Giữ nguyên capture v1. Phiếu v1.1 gắn với người đọc `grader` và mã đầu vào gồm capture, trace, tệp chứng cứ, ca, phiếu gốc và bảng nguồn. Kết quả khóa thêm mã phiếu. Chỉ so từng cặp trên cùng đầu ra.
2. Đọc **điểm dừng trước** ở Story Plan, đề xuất, dàn cảnh duyệt, Writer và PDF. Giữ nguyên 13 mốc. Đúng cảnh, đúng người, đúng thứ tự, nguyên câu khóa, trạng thái nối và phần để mở. Kể cả trong cùng khối, thêm một cử chỉ sau mốc cũng trượt. Đọc theo [hướng dẫn v1](../screenplay-quality-rubric-v1/README.md). Người đọc đối chiếu nghĩa và phần sau câu trích, máy kiểm vị trí, khối, câu khóa, trang và liên kết. Không cộng điểm để bù.
3. Trong `changes` chỉ đọc lại mệnh đề đổi nguồn, mỗi tầng ghi `label` pass/fail, `note` giải thích và `evidence` gồm block, quote và page cho PDF như v1. Xác minh lại cả chủ thể và thứ tự. Trong `scope` nhận định điều cấm và tự do từng cảnh ở từng tầng. Ghi label, note và `anchor` trỏ tới một mốc có dẫn chứng ngay trong cảnh, ví dụ action-2. Mốc gốc trượt không được sửa qua scope.
4. Để nguyên ô trống nếu thiếu hồ sơ. Bằng chứng thiếu hoặc không khớp cho kết quả chưa xác minh. Mốc mất trong bản hoàn chỉnh cần dẫn chứng vị trí bị lược và chấm trượt. Một vi phạm làm trượt liền mạch. Thiếu tầng trước thì chỉ báo lỗi sớm nhất quan sát được. Giữ riêng trạng thái kỹ thuật và bảng chênh lệch.
5. Giữ bốn tiêu chí độc lập của v1 về mạch truyện, quan hệ, thoại hoặc im lặng và nhịp kết. Trong `choice` ghi level, note và hai dẫn chứng Writer theo thứ tự lựa chọn → hệ quả, mỗi dẫn chứng gồm scene, block, quote. Rõ (clear) khi thấy hành động đổi tình huống, đang hình thành (emerging) khi liên hệ còn yếu, mờ (unclear) khi hai nhịp rời nhau. Thiếu dẫn chứng thì chưa xác minh. Cảnh im lặng vẫn đánh giá cử chỉ, tránh ép thêm lời.
6. Trong `timing` ghi từng cảnh gồm kind, seconds và basis. Dùng read với [t,t] khi đo diễn trọn cảnh. Dùng estimate với [thấp,cao] cho ước lượng, ghi cách tính cả hành động và khoảng lặng, tránh đếm trùng thoại đồng thời. Đo riêng tiếng nói chưa đủ để gắn nhãn read. Chỉ cộng các cảnh liên tiếp khi đủ cả phim. Có phần ước tính thì tổng vẫn là ước tính. Thiếu cảnh hoặc số đo sai thì chưa xác minh.
7. So với mục tiêu trong brief. Nằm trọn trong khoảng kể cả biên là within. Hoàn toàn ngắn hoặc dài là short hoặc long. Chỉ chạm biên, cắt qua một biên hoặc bao trùm mục tiêu là overlap, chưa kết luận đủ. Ví dụ 108–120 giây chỉ chạm mốc 120 của 120–180.

Hiệu chỉnh bằng [kiểm thử ngoại tuyến](../../../backend/tests/test_metric_v1_1.py) và [mẫu đọc](../screenplay-quality-rubric-v1/calibration-cases.md). Có mẫu đạt, trượt, im lặng, thiếu dẫn chứng, đảo trước sau, đổi nguồn và giao thời gian. Các nhãn do người đọc chịu trách nhiệm. Không dùng bộ chấm để tự suy đoán ý tác giả.

## 3. Kết quả trên cùng sáu lượt staging

[Hai bước kiểm nguồn và chấm lại](405.gif) · [Bảng so sánh](08-metric.png) · [Báo cáo lượt sinh](https://github.com/thomasMinh1995/firstframe-ai/pull/385)

Trên dev `25be508`, 15/12, cả 6 phiếu v1 mới và 40 phiếu lưu trước đều tái lập được. V1 có 1 ca đạt liền mạch, 3 trượt và 2 chưa xác minh. V1.1 có 2 đạt, 2 trượt và 2 chưa xác minh. Không gọi lại mô hình. 65/65 dòng điểm dừng giữ nguyên cả nhãn lẫn dẫn chứng, gồm cả tầng thiếu dữ liệu.

Trong 290 dòng, chỉ thay 5 nhãn của C2/action-2 ở *Chiếc cúc áo* từ trượt sang đạt. R2–R3 yêu cầu mẹ thực sự khâu, không yêu cầu Huy giữ vạt. Story Plan mục 5 ghi khâu xong. Đề xuất và dàn cảnh duyệt cùng có mũi kim xuyên qua vạt. Writer khối 4 và PDF trang 1 cùng cho thấy Huy nhìn đường chỉ khi bà Lan khâu. Mẹ đặt áo đã sửa ở khối 6. Câu khen mẹ trực tiếp làm yếu hàm ý, còn lỗi chữ ở khối 5. Đánh giá thoại tách khỏi mốc động tác.

Ở *Bát canh để phần*, hành động chia canh và đặt bát trước mẹ làm rõ lựa chọn và hệ quả. Hai bản PDF đều dưới mục tiêu. Ước tính từng cảnh lần lượt 16–29 và 39–65 giây cho *Chiếc cúc áo*, 17–28 và 28–45 giây cho *Bát canh*. Bốn ca khác thiếu Writer. Không suy thời lượng từ số trang hoặc thời gian sinh. Codex thực hiện lượt đọc này. Chưa có phiếu độc lập của người đọc hoặc số đo diễn trọn phim.
