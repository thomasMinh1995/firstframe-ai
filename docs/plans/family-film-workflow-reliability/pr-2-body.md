## Giữ ranh giới cảnh khi chuyển từ Story Plan sang dàn cảnh

Closes #328 · `fix/preserve-scene-boundaries-from-story-plan` → `dev` · Dự toán 400 dòng

Kiểm hai cảnh khóa và brief mở. Không suy số cảnh từ số phần kể chuyện. Mai dừng tay trước khi ba sang giúp ở cảnh hai. Truyền đúng người, trạng thái vật, hành động, câu kết và trật tự trong cả hai luồng.

- Nền dev ___ · Kiểm `python -m pytest -q tests/test_family_story_turns.py tests/test_outline_cut_handoff.py` · Trước/sau ___
- Môi trường, kiểm hồi quy và bằng chứng ___
- Tự review, CI và số dòng ___
