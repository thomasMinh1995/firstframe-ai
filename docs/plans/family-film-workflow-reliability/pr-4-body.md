## Xác minh nguồn của góp ý Critic trên Gemini

Closes #356 · `fix/validate-critic-evidence-on-gemini` → `dev` · Dự toán 300 dòng

Tách lỗi nguồn, model, schema, dịch vụ và dữ liệu phát lại thiếu. Kiểm bảy kỳ vọng BK-07, phân biệt lựa chọn đã chốt với câu hỏi mở. Chỉ sửa lỗi đã tái hiện. Tách kết quả cục bộ và Gemini staging.

- Nền dev ___ · Kiểm `python -m pytest -q tests/test_critic_author_choices.py tests/test_story_plan_review_contract.py` · Trước/sau ___
- Môi trường, kiểm hồi quy và bằng chứng ___
- Tự review, CI và số dòng ___
