# So sánh benchmark theo ca và công đoạn

Chạy ngoại tuyến từ `backend/`. Chỉ dùng thư mục QA riêng. Giữ cả lượt dừng giữa chừng, các bản lưu, phiếu chấm và kết quả so sánh ngoài Git.

```sh
umask 077
python -m scripts.benchmark_diff /path/to/runs.json --vary model > /path/to/comparison.json
```

## Chuẩn bị dữ liệu

`runs.json` là mảng có ít nhất hai lượt. Mỗi phần tử chứa `capture` theo [hồ sơ golden](golden-run-evidence.md). Đặt lượt gốc trước trong mỗi cặp `case_id` và `sample_id`. Dùng `sample_id` riêng cho từng ứng viên của cùng ca. Dùng mã `qa_run_id` duy nhất.

- Với kịch bản, gắn kết quả JSON của [metric v1](metric-v1.md) vào `score` và đường dẫn phiếu vào `score_file`. Có thể bỏ cả hai khi chưa chấm. Công cụ kiểm định danh, trace và snapshot đã khai báo. Việc kiểm nội dung tệp và đọc lại Langfuse thuộc bước lập hồ sơ.
- Với [kiểm dàn cảnh](outline-replay.md), gắn toàn bộ phần tử tương ứng trong `originals` vào `capture.stages.outline_cut_review.review` và ghi `score_file`. Công cụ đối chiếu tên mẫu, bước, timeout và ba hash nếu có thông tin định danh. Với cờ rời, người lập hồ sơ phải kiểm trước khi ghép. Bỏ đối chứng khỏi mẫu A/B.
- Ghi đủ `brief_version`, `dataset_version`, `dataset_sha256`, `metric_version`, `git_sha` (40 ký tự hex), `provider`, `model`, `environment` nếu có và `parameters` dạng từ điển phẳng. Ghi đúng giá trị thực gửi, gồm timeout và chế độ suy luận nếu có. Công đoạn có thể ghi đè provider, model, môi trường và từng tham số.
- Trong từng công đoạn ghi `input_sha256`, `prompt_sha256`, `schema_sha256`, `rules_sha256` (64 ký tự hex thường). Băm đúng dữ liệu và quy tắc đã chạy. Không điền giá trị giả cho bước thủ công.
- Ghi tổng `attempts`, `latency_ms`, `input_tokens`, `output_tokens`, `total_tokens`, `cost_usd` trong công đoạn, kể cả lần thử hỏng. Bỏ trường chưa đo. Chỉ dùng mã lỗi ngắn trong `error` tại bước lỗi hoặc `failure` cùng `last_step` ở capture. Loại khóa, bí mật và dữ liệu cá nhân trước khi ghép.

Ví dụ ghép ba lượt đã lưu theo thứ tự, từ thư mục QA có các thư mục con `r1`, `r2`, `r3`. Trong ví dụ này, hai lượt đầu cùng cấu hình. Lượt cuối chỉ đổi model của Writer.

```python
import json
from pathlib import Path

runs = []
for folder in map(Path, ["r1", "r2", "r3"]):
    row = {"capture": json.loads((folder / "capture.json").read_text())}
    score = folder / "score.json"
    if score.exists():
        row.update(score=json.loads(score.read_text()), score_file=str(score))
    runs.append(row)
Path("runs.json").write_text(json.dumps(runs))
```

## Đọc kết quả

- `runs` và `failed_runs` đếm lượt duy nhất. Mỗi nhóm dùng hợp các bước đã ghi, kể cả bước lỗi và bước thiếu. `summary` và `by_model` đếm toàn bộ lượt trong nhóm. `failed` tính lỗi kỹ thuật của cả lượt, `errors` chỉ đếm lỗi tại bước. Không cộng các mẫu số của nhiều bước.
- Lượt đầu là `baseline`. Chỉ đọc chênh lệch với `repeat` (giống cấu hình) hoặc `variant` (chỉ đổi biến đã chọn). Chọn một trong `model`, `provider`, `git_sha`, `prompt_sha256` hoặc một tham số, ví dụ `parameters.temperature`. Xem `unexpected` khi có biến khác và `missing_config` khi thiếu căn cứ. `incompatible` và `unverified` giữ từng hàng, bỏ phép trừ.
- `delta` bằng lượt sau trừ lượt gốc. `null` nghĩa là chưa đo hoặc chưa thể so. `stop_changes` và `quality_changes` ghi cặp trước, sau. Chất lượng thuộc Writer. `missing` đếm lượt thiếu từng số đo, phiếu không có mốc đã chấm và từng cờ kiểm dàn cảnh chưa biết. Kiểm `trace_status`, mã lượt, `trace_id`, `snapshot` và `score_file` trước khi kết luận.
