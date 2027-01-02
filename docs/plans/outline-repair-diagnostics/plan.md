# PR 1 · Phản hồi cho một lần sửa dàn cảnh

**#803 · Theo phiên bản** · [Kiểm nháp v4 ↔ v5](../verify-story-to-pdf-p0/next-p0.md#g0-repair-1003) trên mốc cũ và [v5 ↔ v6 ↔ v7](../verify-story-to-pdf-p0/next-p0.md#g0-versions) trên bản chọn. Với [các SHA cùng v7](../verify-story-to-pdf-p0/next-p0.md#g0-v7-cross-sha), so cấu hình thực và kiểm riêng quyết định nối. Giữ giới hạn một lần sửa. Ghi riêng cấu hình, cảnh lỗi, hướng sửa và điểm dừng trước Writer.

**Chuyển v3 → v4** · Trên `a534bd0d` dùng v3. Tại `bb5d6293` mã nguồn dùng v4. [Điều kiện #995](../verify-story-to-pdf-p0/next-p0.md#g0-repair-995) yêu cầu xác minh phiên bản trước khi gửi. Kiểm [thứ tự và hệ quả ở cảnh 1](../verify-story-to-pdf-p0/next-p0.md#g0-critic-995), giữ cảnh 2 đã đạt và giới hạn một lần sửa.

**Sau #975 · `9741b083`** · [Chính sách sửa v3](../outline-pull-retry/plan.md) đã vào dev. Kiểm tách biệt [thay đổi prompt và thay đổi chính sách](../verify-story-to-pdf-p0/next-p0.md#g0-scene-craft). Giữ #803 mở đến khi có bằng chứng chất lượng mới.

**Mốc #972 · 01/01/2027** · `outline_repair_policy=2` vẫn áp dụng. [#975](https://github.com/thomasMinh1995/firstframe-ai/pull/975) đề xuất đổi nội dung yêu cầu sửa để nêu số lần kéo và thứ tự, làm đổi khóa phát lại. [Phiếu chuyển phiên bản G0](../verify-story-to-pdf-p0/next-p0.md#g0-repair-975) giữ v3 ngoài lô chính thức cho tới khi merge, triển khai, kiểm cấu hình và xác nhận nháp khác phiên bản không tự nối. Vẫn giới hạn một lần tự sửa. Giữ #803 mở chờ kết quả sinh mới.

[Issue #803](https://github.com/thomasMinh1995/firstframe-ai/issues/803) còn chờ nghiệm thu AI nên dùng `Refs #803`.
Nhánh `fix/outline-repair-diagnostics` vào `dev`, nền `0388888e11ebce664620b9f888a9d96e42a98fa0`.
Dự toán 260–420 dòng. Dừng tại PR 1, chưa đổi quyền chặn, reviewer, model, retry hay giới hạn 16 request.

## Phép đo trước khi sửa

Đóng băng [30 ca phát triển](../../../backend/scripts/outline_diagnostics.py) với SHA-256
`fcd73509b532915f722cc68c297f1f8b170b3c1cd8e3df98014372eafb1bd522`.
Trong backend sạch, SQLite tạm, không nạp .env, chạy cùng script trên nền và ứng viên bằng
`PYTHON_DOTENV_DISABLED=1 python -m scripts.outline_diagnostics`. Để đo nền, dùng bản script đã khóa với
`PYTHONPATH` trỏ đến backend nền và chạy script theo đường dẫn, từ ngoài thư mục backend ứng viên.
So từng ID trước khi tổng hợp. Nhãn P/F/U là kỳ vọng thiết kế, chưa được QA độc lập chấm.
Chỉ đo `outline_cut_problem`. Open nghĩa là hàm không báo lỗi. Uncertain cần quyết định tương ứng khớp thông báo.
Blocked gồm các lỗi còn lại. Đây không phải kết quả Gemini, Writer hay PDF.

| Nhãn | Open | Blocked | Uncertain |
|---|---:|---:|---:|
| P | 10 | 0 | 0 |
| F | 7 | 2 | 1 |
| U | 9 | 1 | 0 |

Ứng viên giữ nguyên cả 30 kết quả. F01 chưa chắc chắn, F02, F05 và U07 bị chặn.
Không đo được giảm tương đối báo sai trên nhóm P khi số ban đầu bằng 0. Cần đánh giá riêng các ca F và U còn mở.
Không dùng các ca đã đọc làm holdout. Dành 30 tình huống độc lập (10 mỗi nhãn) cho QA giữ kín trước đánh giá semantic.

## Phát lại riêng

Khóa hash tệp đầu vào và trình đọc tại máy QA. Dùng 6 run cũ trên 84464e99, ghép snapshot cut_check với
transition của từng scene_generation HTTP 200 theo thứ tự, gộp snapshot lặp y hệt khi nối 503.
Chạy lại kiểm tra cục bộ, scene_assembly.verify theo cảnh và outline_repair.targets trên các bản bị chặn.
Không gọi provider, không lưu văn bản QA vào Git. Đây là phép đo chẩn đoán trên snapshot cố định,
không dựng lại toàn bộ request đã gửi, không dùng để kết luận xác suất sửa thành công.

| Chỉ số trên 10 bản | Nền | PR 1 |
|---|---:|---:|
| Bản bị chặn | 7 | 7 |
| Mã check trong danh sách vi phạm | 9 | 0 |
| Bản có nhắc kiểm hướng di chuyển trong hai bản sai hướng | 0/2 | 2/2 |
| Giữ cả quantity và destination trên bản có hai lỗi này | 1/1 | 1/1 |

## Điều kiện giao

- Chỉ dẫn đúng hành động thứ hai dù bước đầu chưa được nhận diện. Giữ các lỗi độc lập về thứ tự.
- Không lấy câu cuối làm chứng cứ mặc định cho bước thiếu. Giữ nguyên cảnh đạt và số lần gửi.
- Kiểm đỏ rồi xanh tại backend bằng `python -m pytest -q tests/test_targeted_outline_repair.py -k 'movement_hint or public_destination or fallback_evidence'`.
  Nền thiếu movement_direction và nhãn công khai vị trí đặt. Chạy thêm kiểm thử nguồn, tín hiệu, bàn giao và mở đầu.
- Kiểm nhóm outline, checkpoint, giới hạn, 503, Writer, PDF và giao diện 320/390 px với provider giả.
- Tại frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Tăng outline_repair_policy lên 2 vì dữ liệu gửi sửa tham gia khóa replay. Run khác policy bị chặn tiếp tục
  với configuration_changed, vẫn đọc được bản lưu. Kiểm tra các run đang dở trước khi phát hành.
- Dừng khi có thay đổi quyết định chặn ngoài dự kiến, gửi trùng hoặc sai phiên bản. Hoàn tác PR nếu cần,
  không sửa dữ liệu run. Xác minh lại snapshot, trạng thái tiếp tục và PDF sau khi quay về policy tương thích.
