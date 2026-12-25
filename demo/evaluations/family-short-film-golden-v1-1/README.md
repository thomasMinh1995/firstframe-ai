# Bộ sáu brief gia đình v1.1 cho QA

Dùng [manifest](manifest.json) khi **sinh từ brief gốc**. Bộ này kết hợp dữ liệu [v1](../family-short-film-golden-v1/README.md) với [bảng nguồn đã khóa](../../../docs/evaluations/screenplay-quality-rubric-v1-1/README.md). Không tạo bản sao nội dung hay thay tên phiên bản đã ghi trong hồ sơ cũ.

| Trường | Giá trị và cách dùng |
|---|---|
| Bộ đối chiếu | `version=v1.1`, kèm SHA-256 của tệp manifest. |
| Dữ liệu đã gửi | `capture_dataset_version=v1`, `brief_version=v1`. Ghi mã ca và SHA-256 tệp nguồn vào capture theo công cụ gốc. |
| Phiếu | Chạy riêng v1 và v1.1 trên cùng đầu ra. 13 mốc vào, 32 hành động, 13 điểm dừng. Ghi phạm vi sáng tạo và điều cấm riêng. |
| Mẫu | Hai ca hồi quy mở, hai ca phát triển, hai ca QA hồi quy riêng. Tên nhóm `holdout` chỉ nơi lấy tệp v1. Hai ca này đã dùng để hồi quy. Giữ riêng bộ kiểm độc lập #367. |

## Điều kiện đọc

- Chỉ lấy tiêu đề, ý tưởng, ràng buộc và ngôn ngữ khi khởi tạo dự án. Băm JSON UTF-8 theo thứ tự trường ở dưới bằng `pydantic_core.to_json`, trùng định dạng của hồ sơ mở nháp. Không đưa đáp án, phiếu đọc, ví dụ hoặc nhãn QA vào yêu cầu model.
- Dùng mã của [bộ chấm](../../../backend/scripts/metric_v1_1.py) cho bảng nguồn. Định danh bảng dựa trên JSON chuẩn hóa. SHA-256 của tệp brief gốc tính trên byte của cả tệp. Hai phép tính này có đầu vào khác nhau.
- Khi sinh mới, *Chiếc cúc áo* cần mẹ xỏ chỉ, khâu, đặt áo rồi mới hỏi. Theo xác nhận ngày 25/12/2026, Huy giữ vạt áo là lựa chọn sáng tác. Phiếu v1.1 từ brief cho phép bỏ cử chỉ này. Phiếu v1 tiếp tục chấm theo mốc cũ. Khi tiếp tục một bản đã duyệt có hành động này, kiểm cả việc giữ vạt. Ghi thêm mã và phiên bản dàn cảnh đã duyệt trong hồ sơ riêng, không gộp vào kết quả từ brief gốc.
- Nếu tác giả đổi yêu cầu, tạo phiên bản brief mới cùng nguồn xác nhận, bảng chênh lệch, checksum và lượt đo tách riêng. Không thay tệp v1, mẫu số hoặc phiếu cũ.

## Kiểm đầu vào trước khi đo

Từ thư mục này chạy `shasum -a 256 -c SHA256SUMS`. Từ `backend/` với môi trường test cách ly, chạy đoạn sau. Mặc định chỉ đọc bốn ca công khai. QA chỉ định cả `QA_CASES` và `QA_AUDIT` khi kiểm đủ sáu ca. Các tệp đó ở ngoài Git.

```python
import json, os
from hashlib import sha256
from pathlib import Path

from pydantic_core import to_json
from scripts.metric_v1_1 import AUDITS, digest

def read(file):
    return json.loads(file.read_bytes())

def check_file(file, expected):
    assert sha256(file.read_bytes()).hexdigest() == expected
    return read(file)

base = Path("../demo/evaluations/family-short-film-golden-v1-1")
index = read(base / "manifest.json")
original = base / index["source_manifest"]
locked = check_file(original, index["source_manifest_sha256"])
assert locked["version"] == index["capture_dataset_version"] == "v1"
assert len(index["cases"]) == len({r["id"] for r in index["cases"]}) == locked["case_count"] == 6
files = {"working_set": (
    original.parent / locked["working_set"]["file"],
    Path("../docs/evaluations/screenplay-quality-rubric-v1-1/working_set.json"),
)}
if "QA_CASES" in os.environ or "QA_AUDIT" in os.environ:
    files["holdout"] = Path(os.environ["QA_CASES"]), Path(os.environ["QA_AUDIT"])

for split, (cases, audit) in files.items():
    src = index["sources"][split]
    table = read(audit)
    assert src["audit_digest"] == digest(table) in AUDITS
    assert src["sha256"] == locked[split]["sha256"] == table["dataset_sha256"]
    rows = [r for r in index["cases"] if r["source"] == split]
    for item, row in zip(check_file(cases, src["sha256"]), rows, strict=True):
        assert item["id"] == row["id"]
        assert item["brief_version"] == index["brief_version"]
        assert digest(item) == table["cases"][row["id"]]["case_sha256"]
        brief = dict(title=item["title"], idea=item["idea"], constraints=item["constraints"],
                     response_language=item["language"])
        assert list(brief) == index["accepted_input_fields"]
        assert sha256(to_json(brief)).hexdigest() == row["brief_sha256"]
    print(split, len(rows))
```

Kỳ vọng `working_set 4`, thêm `holdout 2` khi cấp đủ tệp riêng. Chạy với Python 3.11 trở lên và giữ bật assert. Nếu bất kỳ mã nào không khớp, dừng trước khi gọi nhà cung cấp và kiểm tra đúng nguồn của tệp.
