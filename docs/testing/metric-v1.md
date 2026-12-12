# Phiếu QA kịch bản gia đình theo metric v1

Dùng [hồ sơ từng bước](golden-run-evidence.md), một ca đã duyệt từ [golden v1](../../demo/evaluations/family-short-film-golden-v1/README.md) và phiếu riêng của từng người đọc hoặc công cụ. Trong container backend staging chỉ chạy `python -m scripts.workflow_readback` theo hướng dẫn đọc trace. Chuyển tệp metadata về thư mục riêng của lượt QA. Chạy lệnh chấm dưới đây từ `backend/` trong checkout cùng SHA, đã cài requirements-dev. Không đưa phiếu hoặc đáp án kiểm cuối vào Git.

```sh
umask 077
python -m scripts.metric_v1 "$RUN/capture.json" "$RUN/case.json" "$RUN/sheet.json" > "$RUN/score.json"
```

## Ghi phiếu

- `case.json` chứa đúng một đối tượng từ tệp ca đã kiểm SHA. Dùng đúng phiên bản brief đã duyệt. Cảnh bắt đầu từ 1, có `entry`, `ordered_actions` và `stop`. Đặt `stop` bằng null chỉ khi tác giả chưa khóa mốc.
- `sheet.json` giữ bảy trường định danh của capture và `workflow_trace_id` khi có. `grader` ghi tên người đọc hoặc công cụ. Không sao chép nhãn giữa các phiên bản.
- Mỗi phần tử `ratings` dùng khóa `bước/số cảnh/mốc`. Bước gồm `story_plan`, `outline_proposed`, `outline_approved`, `writer`, `pdf`. Mốc là `entry`, từng `action-1`, `action-2` theo thứ tự và `stop`. Mỗi phần tử có nhãn `pass`, `fail` hoặc `unverified`, nhận xét `note` và mảng `evidence` với `block`, `quote`. Khối đầu là căn cứ chính. Khi đã cắt rồi kể tiếp, ghi cả hai khối.
- Ở Story Plan, dùng `section-1` theo số mục. Ở dàn cảnh dùng tên trường như `action`, `characters`, `goal`, `location`, `time`. Ở Writer dùng ID khối. Ở PDF thêm số trang `page` bắt đầu từ 1, cùng ID khối bản chọn và trích dẫn thực sự có trên trang. Với bước dở dang, ghi `complete` bằng false ở mục bước trong capture.
- `quality` có bốn mục `arc`, `relationship`, `dialogue_silence`, `ending_pace`. Mỗi mục ghi `scene`, `note`, `evidence` từ Writer và `level` theo [phiếu v1](../evaluations/screenplay-quality-rubric-v1/README.md). Các mức `unclear`, `emerging`, `clear` lần lượt là chưa rõ, có dấu hiệu và rõ. Ở `silent_scenes`, độ tự nhiên của thoại không áp dụng. Vẫn đọc giá trị của cử chỉ và khoảng lặng.
- Ghi `reading.seconds` là khoảng [thấp, cao] theo giây, đo một lần thì lặp số đó. `reading.basis` mô tả cách tính cả động tác và khoảng dừng. Dùng thời lượng từ brief theo bộ đọc hiện hành. Nếu không xác định được mục tiêu hoặc chưa đọc diễn thử, chưa xác minh thời lượng.

Ví dụ trích một dòng của `ratings` trong ca hư cấu

```json
{"pdf/1/stop": {"label": "pass", "note": "Cắt khi con hạ bút.",
                "evidence": [{"block": "b2", "quote": "Con đặt bút xuống.", "page": 1}]}}
```

## Đọc kết quả

`technical` theo dõi đầu ra, lỗi chạy và liên kết trace. `continuity` là kết luận xuyên suốt các mốc. Một mốc bắt buộc có bằng chứng trượt làm cả lượt trượt, dù bước sau sửa được. Xem `stages` để biết từng bước đã sửa hay lặp lỗi. `first_drift` ghi sai lệch mốc, `technical_drift` ghi chênh lệch bằng chứng. Thiếu đầu ra hoặc căn cứ không được tính đạt. `unlocked` chỉ dùng khi nguồn đã duyệt để mở điểm dừng.

Công cụ kiểm vị trí trích dẫn, trật tự khối, vai, lời khóa và nhịp sau điểm cắt. Ở cả hai bản dàn cảnh, công cụ cũng kiểm thứ tự những trích dẫn tách biệt chỉ xuất hiện một lần trong trường hành động. Người chấm vẫn cần đọc trạng thái nhân vật, hành động cùng khối, thứ tự trong một câu, ý nghĩa ở từng bước và cách nối cảnh. Bốn mức nhận xét chất lượng không bù mốc trượt. Thời lượng có thể ngắn, dài, trong khoảng, chỉ giao một phần với mục tiêu hoặc chưa xác minh.
