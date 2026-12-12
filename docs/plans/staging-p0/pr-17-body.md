Closes #353

Đo bản chuẩn staging theo [golden dataset v1](https://github.com/thomasMinh1995/firstframe-ai/tree/dev/demo/evaluations/family-short-film-golden-v1) với một cấu hình model cố định.

- Nhánh `evaluation/benchmark-family-films-on-staging` → `dev`. Dự toán 335 dòng.
- Kiểm `family_benchmark` · Sáu ca mới, không góp ý thủ công → sáu PDF và A/B đạt 5/5 tại dàn cảnh, Writer, PDF.
- SHA, RED/GREEN, bằng chứng, kiểm giao diện và tổng dòng thực tế sẽ được cập nhật trước khi mở PR.
