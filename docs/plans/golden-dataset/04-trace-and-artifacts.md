# Plan 4 — Ghép trace Langfuse và bản trung gian

Issue [#315](https://github.com/thomasMinh1995/firstframe-ai/issues/315). Nhánh `qa/link-langfuse-traces-to-workflow-artifacts`, base `dev` tại `47c38ce1ec9b178887d7cf0c4f3fdcd64dfb6f84`.

## Phạm vi

Thêm tiện ích QA đọc hồ sơ lượt chạy và liên kết snapshot, log Dataset, trace đã đọc lại, cùng bản PDF. Dùng cùng hồ sơ để ghi bước sai đầu tiên theo metric v1. Một trace thiếu có thể dùng snapshot cùng phiên bản làm căn cứ. Điểm xuất phải đối chiếu đúng bản kịch bản đã lưu và các ảnh được chọn.

## Kiểm chứng

1. Chạy `python -m pytest -q tests/test_golden_run_evidence.py` trên dev trước khi thêm tiện ích. Phép kiểm phải thất bại vì thiếu công cụ ghép hồ sơ.
2. Chạy lại đúng test khi công cụ có mặt. Bao phủ một lượt đủ nguồn, một mốc lệch, trace thiếu và PDF/snapshot ảnh không khớp.
3. Kiểm frontend theo chuỗi đầy đủ trong checkout cách ly. Review PR với diff dưới 499 dòng, dự kiến dưới 420. [Mẫu PR](pr-4-body.md)
