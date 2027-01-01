Refs #353
Refs #356
Refs #725
Refs #801
Refs #803
Refs #894
Refs #969
Refs #979

## Sau #998 · G0 v5, P39–P40 và tour

`docs/muc-v5-pdf-tour` → `dev` từ `67ae4417cbb9c5d1ca09bd0d4e4d29f5c71522e4`. Dự toán dưới 220 dòng. Chỉ tài liệu, RED/GREEN không áp dụng.

- G0 dùng phiếu v4 ↔ v5, Writer v55, Critic #999 và phép thử riêng cho #1004. Giữ hai cờ tắt.
- G1 tách số dòng và thao tác sau #996, #1006. Kiểm lại A–E và toàn trình trên cùng SHA.
- Tour mẫu #980 đã đóng. Giữ T3 ở 390 px trong ba hành trình trước G8a.

Đối chiếu policy, prompt và T3 với mã nguồn. Kiểm liên kết, điểm neo, bảng và số liệu lịch sử. Chạy `npm ci` theo lockfile, rồi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Kỳ vọng chỉ Markdown, không có liên kết nội bộ hỏng.

Không gọi model, chạy lô nghiệm thu, đổi cờ hoặc mở G2, G8a hay pilot.
