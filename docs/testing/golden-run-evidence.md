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
