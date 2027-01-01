Refs #353
Refs #356
Refs #725
Refs #803
Refs #979
Refs #980

## Cập nhật G0 và tour nền sau #992

- Ghi bằng chứng #991, tách hồi quy với provider giả khỏi chất lượng đầu ra từng model.
- Tách phiên bản sửa dàn cảnh 3 và 4, phát lại ca 06 và điều kiện chạy lô mới sau #995.
- Ghi riêng bằng chứng tích hợp #993 và ba hành trình cần xác minh trước G8a.

## Kiểm tra

`docs/muc-critic-tour-evidence` → `dev` tại `bb5d62935ae701f967caa4498bc0a30da183e35f`. Dự toán dưới 220 dòng. Chỉ Markdown. RED/GREEN không áp dụng.
Kiểm lại #991 bằng `python -m pytest -q tests/test_scene_voice_and_silence.py tests/test_scene_wording.py` trong backend cách ly. Kỳ vọng 60/60 ca. Chạy riêng sáu tệp theo [báo cáo #995](../verify-story-to-pdf-p0/pr-17-body.md) trên SQLite tạm, kỳ vọng 115/115.
Kiểm các liên kết, SHA, bảng, ngưỡng G1, P31 và U1–U6. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`.
Không đổi cờ, gọi AI, chạy nghiệm thu staging hay cấp quyền mở G2, G8a hoặc pilot.
