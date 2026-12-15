## Tách lời kể khỏi lời nhân vật và kiểm trích dẫn của Critic

Refs #356 · `fix/ground-critic-quotes-and-dialogue` → dev · 360 dòng dự kiến.

Kiểm nguyên văn các dẫn chứng trong cùng đoạn. Không ghép qua đoạn khác hoặc bỏ câu giữa. Phân biệt cách gọi trong lời kể và xưng hô trong thoại. Không tự đặt thêm thoại hay thay quyền chọn của tác giả. Kiểm phản hồi Gemini lưu ở #460, đối chứng sai và đúng, hồi quy BK-07. Không nới bộ kiểm nguồn.

Dự kiến kiểm `python -m pytest -q tests/test_critic_dialogue_evidence.py tests/test_critic_evidence_quotes.py tests/test_revision_review.py` cùng các yêu cầu trong [kế hoạch](plan.md). Ghi SHA nền, kết quả và kích thước diff khi triển khai.
