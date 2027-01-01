Refs #297
Refs #353
Refs #356
Refs #725
Refs #803
Refs #969
Refs #979

## G0 v5–v7 và hồi quy T3 sau #1010

`docs/muc-g0-v7-evidence` → `dev` từ `57e4ead3fde93b98f13bc86b9991d72f4cc14051`. Dự toán dưới 220 dòng. Chỉ tài liệu, RED/GREEN không áp dụng.

- Tách phiên bản theo SHA, kiểm nháp hai chiều và khóa cấu hình lô 4+2.
- Ghi đối chứng Story Plan, Critic, Writer. Giữ nguyên ngưỡng và hạn mức.
- Cập nhật bằng chứng staging, T3 lần đầu và lần chạy lại. G0, G1 và G8a còn chờ nghiệm thu.

Từ backend cách ly, Python 3.13, SQLite tạm, provider giả và tắt dotenv, chạy `python -m pytest -q tests/test_scene_evidence_rhythm.py tests/test_scene_continuity_duration.py tests/test_shared_task_parent.py tests/test_partial_address_clarification.py tests/test_gemini_outline_limit.py::test_checkpoint_without_outline_repair_policy_is_not_resumed`. Kỳ vọng 83 ca đạt.

Từ frontend dùng `npm ci --offline` theo lockfile, rồi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Đối chiếu các SHA, phiên bản Writer, bảng, liên kết, số liệu cũ và U1–U6. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.

Không gọi model thật, không chạy lô staging, không đổi cờ hoặc mở pilot.
