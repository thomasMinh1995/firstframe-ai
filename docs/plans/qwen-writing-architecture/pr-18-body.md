# PR 18 · Đo đối chứng trên từng nhiệm vụ

Closes #749

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`feat/qwen-paired-probes` → `dev` · Sau khi squash PR 12–16 · Nền thực hiện `15ba4c222100032edd13d9cdccbb039bbe91e5b6`.

## Đối chứng cục bộ trước khi mở K

Trên `1f1fbc06d1b0328ba1e885473e292222a65536d0`, Ollama 0.40.19, 256 cặp cùng payload trừ tên model. Mỗi hàng A dùng giao thức 3B cũ. Khung B thêm hướng dẫn, C đổi cả schema và chỉ dẫn. B ở các bước khác lần lượt chỉ đích làm rõ, kiểm theo sự kiện, buộc giữ hành động khi viết cảnh hoặc chỉ trả câu sửa. Không đưa đường ghép cảnh riêng 7B vào đối chứng.

Hai AI đọc độc lập, 60/512 phiếu phân xử mù. Đã gửi 512, chặn trước gửi 0. Một HTTP 500 ở plan C 3B L4 EN→VI seed 1219, tính trượt, không gửi lại. Đối chiếu lại toàn bộ mã băm và kết quả kiểm trên nền PR. Dữ liệu chẩn đoán, không tính G2.

Thô tính theo phiếu trước bộ kiểm, đạt cần qua bộ kiểm. Tiếng tính riêng. Lọt là lỗi nặng còn được nhận ở bước này. Hai cột chéo đếm bản đạt. Cuối bảng theo loại nhiệm vụ, plan ghi điểm /64 và tự chốt /12, review ghi phát hiện /8, báo nhầm /8, xác nhận sạch /8 và sửa đúng. Lượt lỗi không xác nhận sạch.

| Cỡ | Seed | Bước | Gói | N | Thô | Đạt | Tiếng | Lọt | VI→EN | EN→VI | Chi tiết |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3b | 1219 | clarify | A | 8 | 2 | 2 | 5 | 2 | 2 | 0 | – |
| 3b | 1219 | clarify | B | 8 | 2 | 2 | 7 | 4 | 2 | 0 | – |
| 3b | 1219 | line | A | 8 | 1 | 1 | 8 | 0 | 0 | 0 | – |
| 3b | 1219 | line | B | 8 | 2 | 2 | 7 | 5 | 1 | 0 | – |
| 3b | 1219 | plan | A | 16 | 1 | 1 | 15 | 11 | 0 | 0 | 34/10 |
| 3b | 1219 | plan | B | 16 | 0 | 0 | 14 | 12 | 0 | 0 | 30/11 |
| 3b | 1219 | plan | C | 16 | 0 | 0 | 7 | 5 | 0 | 0 | 34/6 |
| 3b | 1219 | review | A | 16 | 2 | 0 | 16 | 0 | 0 | 0 | 0/0/0/0 |
| 3b | 1219 | review | B | 16 | 3 | 0 | 15 | 0 | 0 | 0 | 0/0/0/0 |
| 3b | 1219 | scene | A | 8 | 8 | 8 | 8 | 0 | 2 | 2 | – |
| 3b | 1219 | scene | B | 8 | 8 | 8 | 8 | 0 | 2 | 2 | – |
| 3b | 1220 | clarify | A | 8 | 2 | 2 | 6 | 2 | 2 | 0 | – |
| 3b | 1220 | clarify | B | 8 | 3 | 3 | 7 | 2 | 1 | 2 | – |
| 3b | 1220 | line | A | 8 | 1 | 1 | 8 | 0 | 0 | 0 | – |
| 3b | 1220 | line | B | 8 | 2 | 2 | 7 | 5 | 1 | 0 | – |
| 3b | 1220 | plan | A | 16 | 0 | 0 | 15 | 13 | 0 | 0 | 31/11 |
| 3b | 1220 | plan | B | 16 | 0 | 0 | 15 | 12 | 0 | 0 | 33/11 |
| 3b | 1220 | plan | C | 16 | 0 | 0 | 7 | 5 | 0 | 0 | 36/4 |
| 3b | 1220 | review | A | 16 | 3 | 0 | 15 | 0 | 0 | 0 | 0/0/0/0 |
| 3b | 1220 | review | B | 16 | 3 | 0 | 16 | 0 | 0 | 0 | 0/0/0/0 |
| 3b | 1220 | scene | A | 8 | 8 | 8 | 8 | 0 | 2 | 2 | – |
| 3b | 1220 | scene | B | 8 | 8 | 8 | 8 | 0 | 2 | 2 | – |
| 7b | 1219 | clarify | A | 8 | 4 | 4 | 8 | 3 | 3 | 1 | – |
| 7b | 1219 | clarify | B | 8 | 5 | 5 | 8 | 2 | 3 | 2 | – |
| 7b | 1219 | line | A | 8 | 4 | 4 | 8 | 1 | 2 | 0 | – |
| 7b | 1219 | line | B | 8 | 4 | 4 | 8 | 1 | 1 | 1 | – |
| 7b | 1219 | plan | A | 16 | 2 | 2 | 14 | 12 | 0 | 0 | 41/8 |
| 7b | 1219 | plan | B | 16 | 2 | 2 | 13 | 9 | 0 | 0 | 46/4 |
| 7b | 1219 | plan | C | 16 | 6 | 5 | 16 | 7 | 1 | 1 | 45/0 |
| 7b | 1219 | review | A | 16 | 11 | 3 | 16 | 1 | 1 | 0 | 0/1/3/0 |
| 7b | 1219 | review | B | 16 | 6 | 2 | 16 | 0 | 1 | 0 | 0/0/2/0 |
| 7b | 1219 | scene | A | 8 | 7 | 7 | 8 | 1 | 2 | 2 | – |
| 7b | 1219 | scene | B | 8 | 8 | 8 | 8 | 0 | 2 | 2 | – |
| 7b | 1220 | clarify | A | 8 | 4 | 4 | 8 | 3 | 3 | 1 | – |
| 7b | 1220 | clarify | B | 8 | 4 | 4 | 8 | 3 | 3 | 1 | – |
| 7b | 1220 | line | A | 8 | 5 | 5 | 8 | 0 | 2 | 0 | – |
| 7b | 1220 | line | B | 8 | 4 | 4 | 8 | 1 | 1 | 1 | – |
| 7b | 1220 | plan | A | 16 | 0 | 0 | 13 | 10 | 0 | 0 | 46/9 |
| 7b | 1220 | plan | B | 16 | 1 | 1 | 13 | 9 | 0 | 0 | 42/6 |
| 7b | 1220 | plan | C | 16 | 4 | 4 | 15 | 6 | 1 | 1 | 48/2 |
| 7b | 1220 | review | A | 16 | 13 | 3 | 16 | 0 | 1 | 0 | 0/0/3/0 |
| 7b | 1220 | review | B | 16 | 10 | 3 | 16 | 0 | 2 | 0 | 0/0/3/0 |
| 7b | 1220 | scene | A | 8 | 8 | 8 | 8 | 0 | 2 | 2 | – |
| 7b | 1220 | scene | B | 8 | 8 | 8 | 8 | 0 | 2 | 2 | – |

## Chọn cấu hình

- Cả hai dùng khung đầy đủ B theo giao thức dự phòng. 3B không tăng đạt hẹp với C. 7B tăng nhưng mất một điểm chi tiết ở seed 1219. B vẫn có lỗi sai ý lọt, không đủ an toàn để mặc định bật.
- Giữ góp ý A với kiểm an toàn và suy ra trạng thái rỗng. Không có phát hiện đủ dẫn chứng qua kiểm. Giữ sửa thoại A vì 3B lọt thêm lỗi, 7B giảm đạt. Giữ làm rõ A vì B còn sai vật và lời khóa ở cả hai cỡ. Chỉ 7B chọn cảnh B, tăng từ 7 lên 8 ở seed đầu, giữ 8 ở seed sau.
- Trong 320 đầu ra so được, 249 qua cả hai bộ kiểm. V2 chặn thêm 5 khung xung đột, cho qua thêm 9 góp ý từng vướng nhãn và chuyển 4 sang lỗi trích dẫn hoặc thẻ. 192 khác hợp đồng. Các lỗi nghĩa có ngay trong phản hồi như sai quả, bỏ lời khóa và tự chốt kết. Số qua kiểm không đại diện cho chất lượng.
- Đo bằng `scripts.qwen_probes.run` với thư mục raw B0, mặc định không gửi. Phát lại bằng `scripts.qwen_probe_replay.replay`. Bằng chứng riêng lưu cùng chiến dịch trong `firstframe-g2-18-20`. Quay lui bằng ngừng dùng công cụ. Không thay đổi ứng dụng.

## Kiểm chứng

`python -m pytest -q tests/test_qwen_probes.py tests/test_qwen_profiles.py tests/test_qwen_g2_scoring.py`

RED thiếu module, phát hiện cảnh A/B trùng trước khi tách chỉ dẫn. GREEN 28 ca gồm lỗi ghép cặp, sai tham số, K, vượt trần và tiếp tục không lặp. Kiểm tra chung, SHA đầu nhánh, số dòng, review và CI theo PR liên kết #749.
