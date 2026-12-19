# PR 1 · Chốt thiết kế và cách chấm

Closes #635

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`docs/qwen-g2-protocol` → `dev` · Bắt đầu từ nền đã xác minh · Dự toán +430 / −0 = 430 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền triển khai `9d33ef61c970ee7f20a895eef27e056898daa195`.

## Phạm vi và điều kiện nhận

**Chốt G2, phạm vi và ngân sách trước khi xem đầu ra mới.**

- `docs/plans/qwen-writing-architecture/{plan,kien-truc,danh-gia-g2,phieu-cham}.md` và `pr-1-body.md`.
- Chốt giả thuyết, ngưỡng, mã băm đề cũ, hai nhóm đề, cách làm mù và giới hạn. Chỉ đưa vào Git mẫu thân PR hiện hành. Ghi người giữ K và băm của tệp riêng khi có, không đưa đề K hoặc phiếu đáp án vào repo.
- **Quay lui** — Sửa tài liệu và tăng phiên bản giao thức trước khi dùng. Không áp dụng ngược cho số đo cũ.

## Kiểm chứng

Lệnh tại `gốc repo`.

```sh
git diff --check origin/dev...HEAD && git diff --numstat origin/dev...HEAD
```

- RED dự kiến — N/A, tài liệu trước khi triển khai. Kiểm không điều khoản nào làm giảm ngưỡng của giai đoạn 2.
- GREEN cần đạt — Đối chiếu bốn hướng, hai đường, cả hai L1 đích Anh, 288 lượt riêng và 9.728 lần gửi tối đa. Kiểm liên kết và những ca tính điểm sát ngưỡng.
- RED/GREEN hành vi N/A. Đối chiếu đủ bốn hướng, hai đường, điều kiện riêng L1, trần và 1.024 tổ hợp giả lập theo từng hướng.
- Chỉ đưa kế hoạch và mẫu đầu tiên vào PR này. Tách bốn đề K với hai tác nhân AI soạn và kiểm độc lập ngoài Git. Chưa dùng kết quả mới để điều chỉnh tiêu chí.
- Xem diff, SHA, kiểm tra và trạng thái squash trên PR. Chỉ đưa vào `dev` khi đủ review và CI áp dụng thành công.
