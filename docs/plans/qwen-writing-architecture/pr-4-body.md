# PR 4 · Chấm từng hướng và kiểm lỗi nghiêm trọng

Closes #638

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`feat/qwen-g2-scoring` → `dev` · Sau khi squash PR 3 · Dự toán +351 / −18 = 369 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền triển khai `0eb20d93acd556c7b80c5b2d905d4d97b02d0422`.

## Phạm vi và điều kiện nhận

**Bắt được cả ca 31/32 vẫn trượt, báo riêng hồi quy và G2.**

- Mới `backend/scripts/score_qwen_g2.py` và dữ liệu kiểm tổng hợp ngoài ứng dụng.
- Đọc manifest, nhật ký, kết quả hai người đọc và biên bản xử lý khác biệt. Xác thực khóa, tập ID và cấu hình đã khóa, tách từng trục, mọi lỗi lọt và chi phí. Tạo bảng từng hướng với mẫu số và bảng so cặp. Tách trạng thái không đủ dữ liệu với không đạt. Không dùng bộ đếm từ làm người chấm nghĩa.
- **Quay lui** — Khóa bản xuất, chạy lại trên log gốc bằng phiên bản bộ chấm đã kiểm. Nếu thay quy tắc, đăng ký lại riêng và lưu cả hai kết quả.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_qwen_g2_scoring.py tests/test_qwen_journeys.py
```

- RED dự kiến — Dữ liệu 31/32 thiếu L1 đích Anh, 30/32 dồn lỗi một hướng, lỗi lọt rồi timeout, thiếu khóa và trùng model. Kiểm từ chối fake, replay hoặc thiếu K.
- GREEN cần đạt — Mọi tình huống ở mục 5 của phiếu chấm đúng quyết định. Chỉ tính L một lần khi cộng chi phí, giữ mẫu số khi dừng. Không chia cho 0, không trộn SHA, không lấy đợt tốt hơn.
- RED trên `0eb20d9` — 11 ca mới trượt vì chưa có công cụ chấm, 19 ca hành trình qua. GREEN sau khi bổ sung đợt tổng hợp 48 lượt — 31/31 qua. Dữ liệu giả có 48 lượt riêng, hai bảng 32, không gọi model.
- Từ `backend/` chạy `python -m scripts.score_qwen_g2 "$B0_DIR/bundle.json"`. Tệp nằm ngoài Git, theo mẫu `test_locked_round_duplicate_blind_ids_and_tamper`. Thiếu hoặc sai bằng chứng thì thoát 2. Không xuất văn bản đầu vào.
- `manifest` khóa một model, đợt, SHA, mã cấu hình và công cụ. `order` là `fingerprint` danh sách ID theo đúng thứ tự. `group=H` chỉ hồi quy L+H, `K` cho L+K, `HK` cho cả hai. `entries` mỗi ID ghi mã mờ, đường dẫn tuyệt đối `report` và `sha256` của nó, hai `ratings` độc lập, thêm `decision` của người thứ ba nếu khác nhau.
- Các phiếu ghi `blind_id`, `reader`, `language` và `meaning` nhận `pass/fail/unknown`, `critical` nhận `clear/leak/unknown`, dẫn chứng `evidence` và `first_error` nếu có. Dùng `paired` trên các khóa giống nhau. `confirmed` kiểm cả hai đợt, bản khóa, thứ tự ngược và chứng cứ mới. B0 hoặc phiếu AI chỉ là số liệu sơ bộ.
- Xem diff, SHA, kiểm tra và trạng thái squash trên PR. Chỉ đưa vào `dev` khi đủ review và CI áp dụng thành công.
