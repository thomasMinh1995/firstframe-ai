Refs #353

## Nghiệm thu hồi quy sáu phim gia đình sau #845

`docs/verify-six-family-films-on-staging` → `dev` trên `56ea79928edb503fd8f02701725c88719b6ac27f`. [Plan](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/verify-six-family-films-on-staging/docs/plans/verify-six-family-films-on-staging/plan.md) · [Báo cáo](https://github.com/thomasMinh1995/firstframe-ai/blob/docs/verify-six-family-films-on-staging/docs/evaluations/step-13-family-films-on-staging.md) · [Staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52076337554).

- **Chưa nghiệm thu.** Giữ #385 nháp. Sáu brief v1 gốc, dự án và dàn cảnh sinh mới. Không góp ý tay, không chạy bù. Giữ nguyên niêm phong #367. Hai sự kiện PDF, một tệp khớp đủ 12/12 khối. Ca 02 mất gói kiểm sau gián đoạn SSH. Ca 04 có phản hồi bị cắt.
- **A/B** chưa có dàn cảnh áp dụng. B có hai nhịp kết trên bản bị loại. Chưa xác minh 2/2 trên đường tới PDF. Không gọi nhánh kiểm tham chiếu. Đối chiếu v1.1 riêng trên cùng năm hồ sơ có văn bản.
- **Langfuse** ghi 42 lần gọi, khớp bộ đếm miễn phí, 3 lỗi 503. Có 30 lượt đối soát đủ, 11 chỉ có trace và 1 thiếu mã băm đầu ra. Gemini Developer không gắn billing.
- **Kiểm thử** trong bản sao tách biệt, dotenv tắt, SQLite tạm. Đỏ/xanh không áp dụng vì chỉ đo và viết báo cáo. Mốc đối chứng là lượt 01 trên `a9b0148`.
- `python -m pytest -q tests/test_metric_v1*.py tests/test_golden_run_evidence*.py tests/test_workflow_trace.py tests/test_stage_models.py tests/test_object_reference.py tests/test_scene_dialogue_timing.py tests/test_author_action_sequence.py tests/test_stream_story_transition.py` đạt 455/455. Các phiếu đủ hồ sơ đã chấm qua `scripts.golden_run_evidence` và `scripts.metric_v1`.
- `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt, 53 nhóm frontend. Dự toán 100–260 dòng. Kiểm phạm vi thực tế, dữ liệu riêng và diff trên SHA đã chốt.
