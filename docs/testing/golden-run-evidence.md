# Hồ sơ bằng chứng cho một lượt golden dataset

Lưu hồ sơ trong thư mục QA cách ly. Sau khi lưu các snapshot cùng lượt, chạy từ backend:

```sh
python -m scripts.golden_run_evidence /path/to/run/capture.json > /path/to/run/evidence.json
```

`capture.json` ghi `qa_run_id`, `case_id`, `project_id`, `brief_version`, `metric_version`, `git_sha` và `model`. Ghi thêm `provider`, `parameters`, `dataset_version` và `dataset_sha256` nếu có.

| Giai đoạn trong `stages` | Tệp JSON ở trường `snapshot` |
| --- | --- |
| `brief` | Brief đã nạp trong lượt QA |
| `story_plan` | Bản Story Plan của dự án |
| `outline_proposed` | Cảnh AI đề xuất trước duyệt |
| `outline_approved` | Dàn cảnh có quyết định duyệt của tác giả |
| `writer` | Snapshot kịch bản được áp dụng |
| `pdf` | Snapshot lựa chọn chứa kịch bản và ID ảnh |

Thêm `trace_id` và `trace_readback` ở bước Langfuse đã đọc được. Tệp đọc lại chứa `trace_id` và `observations`. Có thể ghi `dataset_runs` cùng xuất xứ prompt tại từng bước. Các đường dẫn tương đối nằm trong thư mục lượt chạy.

Mục `pdf` ghi `file`, `sha256` của PDF lúc tải, `selection_id` và `expected_image_ids` theo cảnh. Báo cáo kiểm bản kịch bản đã lưu khớp snapshot chọn, ảnh đã chọn và byte PDF. Kiểm nội dung và ảnh nhúng được thực hiện trên chính PDF trong lượt chấm.

Mục `findings` lưu các sai lệch do người chấm xác định, mỗi sai lệch gồm `stage`, `requirement` và `observed`. Báo cáo chọn bước sớm nhất có snapshot đối chiếu. Khi bước trước đó thiếu bằng chứng, ghi `earliest_observed` và giữ trạng thái thiếu cho bước tương ứng.

## Đọc lại một lượt staging

Trong thư mục riêng của lượt QA, đặt `environment` là `staging`, ghi `workflow_trace_id`, `run_binding` là `binding.json` và `trace_readback` là `readback.json` ở cấp gốc của capture. Không đưa thư mục này vào Git. Chỉ hồ sơ cũ không có các trường staging mới dùng kiểm tra ID đơn giản.

1. Khi mở lượt, lưu độc lập bảy trường định danh ở trên và `workflow_trace_id` trong binding. Ghi thêm ba cặp khi nhận checkpoint. `story_plan` chứa `[source.id, source.version_id]`, `outline_approved` và `writer` mỗi mục chứa `[id, version]`. Không suy ngược từ PDF. Ghép ca và lượt dựa trên sổ này vì Langfuse chỉ lưu mã băm nội dung. Hồ sơ QA cần được bảo quản riêng, việc đối chiếu không xác thực được sổ bị sửa đồng thời với dữ liệu.
2. Giữ thứ tự khóa JSON khi lưu bản API. Brief thủ công gồm `idea` và `constraints`, nháp tự động thêm `answers` lúc bắt đầu. Lưu `ScenePlanSource` của bản được dùng tạo dàn cảnh, mảng cảnh đề xuất sau sửa tự động trước duyệt, `SceneOutline`, `Screenplay` và `ScreenplaySelection`. Đặt `stages.pdf.include_images` là `false` khi tải PDF chữ dù đã chọn ảnh. `expected_image_ids` luôn là danh sách theo cảnh lúc chọn.
3. Trên backend staging, đọc bằng ID từ lượt chạy. Lệnh chỉ đọc metadata đã lọc, theo từng trang, không gọi model. Lưu stdout vào thư mục QA. Đợi đồng bộ rồi đọc lại cùng ID nếu thiếu bước.

```sh
umask 077
python -m scripts.workflow_readback --project firstframe-staging --trace-id "$TRACE_ID" > "$RUN/readback.json"
python -m scripts.golden_run_evidence "$RUN/capture.json" > "$RUN/evidence.json"
```

Kiểm từng `trace_status` và `observation_ids`. Bản áp dụng và `cut_check` đúng nội dung đều phải có trước Writer. Luồng nháp và thủ công có thể đảo thứ tự hai sự kiện này. Đối chiếu cảnh theo ID và mã băm, tránh dựa vào thứ tự trả về. Khi có nhiều phiên bản, cần một chuỗi bằng chứng khớp bản đã chọn.

`unverified_stages` liệt kê bước còn thiếu bằng chứng. `mismatch` báo có dữ liệu trái nhau và `trace_issue` ghi vị trí cần kiểm. `first_drift` là lỗi có căn cứ sớm nhất, với `earliest_observed` nếu còn khoảng trống trước đó. Không có sai lệch ghi nhận vẫn có thể thiếu bằng chứng. Đây là kiểm xuất xứ, phần chấm nội dung theo [metric v1](../evaluations/screenplay-quality-rubric-v1/README.md) phải thực hiện riêng.
