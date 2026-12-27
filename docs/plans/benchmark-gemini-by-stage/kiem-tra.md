# Cách kiểm trước khi dùng kết quả so model

Kết quả của [bước 11](ket-qua.md) được đọc trên SHA `6b27c35021d42605dfe4fb358b53a668ffe63534`. Dùng checkout sạch, Python 3.11 trở lên trong môi trường kiểm thử, SQLite tạm, không nạp dotenv. Không đưa prompt, lời phim, mã trace, phiếu riêng hay khóa vào Git. Không chạy đoạn kiểm trong tiến trình web.

## Đọc trên cùng dữ liệu

1. Kiểm SHA-256 và làm theo [manifest](../../../demo/evaluations/family-short-film-golden-v1-1/README.md). Từng đợt có sáu mã dự án và sáu trace riêng. Khớp SHA của phiên bản triển khai, ID ca, mã băm brief và cả bốn trường khởi tạo, tách các phiên bản phiếu. Phiếu v1.1 bổ sung không ghi đè phiếu v1.
2. Với từng lần gửi, ghép nhật ký provider với sự kiện sinh trong đúng trace theo số lần, công đoạn và mã băm input, prompt, schema. Mỗi sự kiện chỉ được dùng một lần. So phiên bản trả về với model trong trace và model yêu cầu. Với HTTP 200 kiểm thêm mã băm thô, bản đã phân tích và usage. Với lỗi lưu mã HTTP, trạng thái, lần gửi lại và để trống phiên bản model nếu không được trả về. Không gán model thành công từ trường yêu cầu mặc định.
3. Đọc lại bằng `scripts.metric_v1.score_run` và `scripts.metric_v1_1.score_run` khi có phiếu. Đối chiếu điểm, mốc và lỗi theo đúng bản đã lưu. So dàn cảnh thô lần đầu với đề xuất, tách phiếu bổ sung sau tự sửa. Đọc `raw-audit` là lần đầu, không thay bằng lần cuối. Đối chiếu Writer, bản chọn và PDF bằng [kiểm bản in](../review-screenplay-before-pdf/plan.md).
4. Khi phát lại, dựng lời gọi ở các điểm `service.plan`, `suggest_scenes` với kiểm dàn cảnh, `write_scene` và `review_scene` trên bản nguồn riêng từng bước. Dùng provider ngoại tuyến, cấm kết nối. So thân yêu cầu sau `GeminiProvider._prepare` với cùng mẫu khi chỉ thay tên model. Kiểm cùng thứ tự bước và ba SHA-256 so với yêu cầu đã lưu trước khi đọc phản hồi. Dừng nhánh nếu không khớp. Không chuyển đầu ra từ SHA cũ sang điểm chất lượng của SHA mới.
5. Với cặp sinh thật sau này, giữ một hàng riêng cho mỗi model. Tách nhóm, mã ca, số cảnh, loại thao tác và lần lặp bằng `case_id` và `sample_id`. Cùng SHA, cùng dấu băm bộ kiểm, cùng tham số chuẩn hóa. Chỉ tách trường model khỏi tham số sau khi đã kiểm nó khớp model yêu cầu. Mỗi mẫu có ID lượt khác nhau, có dấu băm nguồn, tệp đầu ra, nhãn trước và sau lọc, phiếu, thời gian, lỗi, token và chi phí có đơn vị hoặc chưa đo.

## Kiểm khả năng đọc lại

Chạy trong thư mục `backend` trên dữ liệu thử. Lệnh cuối chỉ dùng khi đã có manifest QA riêng ở dạng danh sách các bản ghi `capture`, kèm `score` và `score_file` nếu có. Kết quả đầy đủ chỉ giữ trong vùng QA.

```sh
python -m pytest -q tests/test_benchmark_diff.py
python -m pytest -q tests/test_gemini_provider.py tests/test_gemini_backend.py tests/test_gemini_probe.py tests/test_gemini_scene_review.py tests/test_provider_factory.py tests/test_staging_gemini.py tests/test_workflow_trace.py tests/test_langfuse_export.py tests/test_golden_run_evidence.py tests/test_golden_run_evidence_staging.py tests/test_metric_v1.py tests/test_metric_v1_1.py tests/test_outline_replay.py tests/test_print_review.py tests/test_provider_checkpoint_recovery.py
python -m scripts.benchmark_diff "$QA_MANIFEST" --vary model > "$QA_REPORT"
```

Kiểm so sánh ngoại tuyến với 76 yêu cầu dựng lại. Lấy hai cấu hình mô phỏng dùng chung dấu băm của từng yêu cầu. Đổi riêng tên model báo `variant` đúng 76/76. Thay thêm một trong mười trường input, prompt, schema, bộ kiểm, timeout, SHA, provider, metric, dữ liệu hoặc môi trường báo `incompatible` đúng 760/760. Bỏ từng dấu băm bắt buộc trong bốn trường đầu báo `unverified` đúng 304/304. Không coi `variant` là bằng chứng đã gửi hoặc đã đạt.

## Tái hiện giới hạn cấu hình và trace

Đoạn sau chạy cục bộ từ `backend`, dùng dữ liệu giả, không kết nối dịch vụ và không tạo trace thật.

```python
import os
from unittest.mock import patch

from app.application.draft_workflow import configuration
from app.application.trace_policy import export_fields
from app.infrastructure.gemini_provider import GeminiProvider

lite, flash = "gemini-3.5-flash-lite", "gemini-3.8-flash"
steps = ("planning", "scene_generation", "outline_cut_review",
         "screenplay_generation", "screenplay_review")

def snapshot(changed=None):
    return configuration([GeminiProvider(flash if i == changed else lite, "offline")
                          for i in range(4)])

with patch.dict(os.environ, FIRSTFRAME_ENV="staging", PYTHON_DOTENV_DISABLED="1",
                FIRSTFRAME_LANGFUSE_ENABLED="true", FIRSTFRAME_WORKFLOW_TRACING="true",
                GEMINI_MAX_CALLS="16", GEMINI_TIMEOUT_SECONDS="180",
                GEMINI_RUN_OUTPUT_TOKENS="65536"):
    original = snapshot()
    for i in range(4):
        trial = snapshot(i)
        assert trial != original
        trial["providers"][i]["model"] = lite
        assert trial == original
    for configured in (lite, flash):
        os.environ["GEMINI_MODEL"] = configured
        for model in (lite, flash):
            rows = [export_fields(dict(name=s, model=model, as_type="generation",
                                       metadata=dict(provider="gemini"))) for s in steps]
            assert all(row["name"] == s for row, s in zip(rows, steps, strict=True))
            print(configured, model, sum(row.get("model") == model for row in rows))
```

Trên nền đo, thay một trong bốn vị trí provider đều tạo cấu hình khác. Điều này chưa xác minh khả năng tiếp tục nháp với năm lựa chọn tách rời. Kết quả lọc tên model của bốn hàng theo thứ tự là 5, 0, 0, 5. Chỉ giữ tên khi trùng cấu hình chung trong phép thử này. [Bộ lọc](../../../backend/app/application/trace_policy.py) còn hỗ trợ hậu tố phiên bản nhất định của model đang cấu hình.

Cần #354 xác minh riêng người gửi ở [luồng nháp](../../../backend/app/application/draft_workflow.py) và [sinh, kiểm dàn cảnh](../../../backend/app/application/scene_suggestions.py). Kiểm đồng thời model yêu cầu, phiên bản trả về và dữ liệu đã lọc thực sự đến Langfuse. Giữ danh sách model được phép và nguyên tắc không xuất nội dung. Không tắt lọc để có tên model.

Ở [Critic](../../../backend/app/application/screenplay_review.py), mỗi cảnh có tổng ngân sách 60 giây, khác giới hạn chung 180 giây. Khóa chính sách và lưu thời gian còn lại của từng yêu cầu. Không suy ra khác biệt model từ một cặp có ngân sách thời gian khác nhau.
