Refs #367

Bước 12 · `feat/seal-independent-family-film-holdouts` → `dev` từ `607fda9bd634aba9213330ccb4ccf3e4434fff74` · 270–465 dòng dự kiến. [Plan](https://github.com/thomasMinh1995/firstframe-ai/blob/feat/seal-independent-family-film-holdouts/docs/plans/seal-independent-family-film-holdouts/plan.md).

- Backend cách ly, SQLite tạm, tắt dotenv. Đỏ rồi xanh bằng `python -m pytest -q tests/test_family_holdouts.py` và hồi quy ___
- Frontend, kiểm diff, số dòng và SHA ___
- Kiểm ngoài Git và đối chiếu manifest ___
- Chưa mở ca, chưa chấm, chưa gọi model. Chờ #355 và bước 18. Giữ Gemini tắt billing.
