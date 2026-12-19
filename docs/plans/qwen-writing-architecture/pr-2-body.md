# PR 2 · Đo đúng từng model và từng lần gọi

Closes #636

[Kế hoạch](plan.md) · [Kiến trúc](kien-truc.md) · [Đánh giá G2](danh-gia-g2.md) · [Phiếu chấm](phieu-cham.md)

`feat/qwen-g2-profiles` → `dev` · Sau khi squash PR 1 · Dự toán +313 / −53 = 366 dòng, gồm tài liệu và kiểm thử.
Nền lập kế hoạch `070734c727a27c0e75b5e6f4e29cd813343707e6`. Nền triển khai `ee005dbed00cc8aa96ef02a7f0b9f8ac87fb63df`.

## Phạm vi và điều kiện nhận

**Đổi model thật ở cả bốn vai trò, chặn sai digest trước lần sinh đầu.**

- `backend/scripts/check_writing_language.py`, mô-đun dự kiến `scripts/qwen_profiles.py`. Đối chiếu `app/infrastructure/ollama_provider.py`, không thay mặc định provider.
- Thêm `--model` theo danh sách hai model và digest, mặc định giữ 3B để tương thích. Truyền cùng lựa chọn vào Capture, metadata, 4 provider tạo nháp và từng factory tay. Theo dõi băm system đã nối schema, format, timeout thực, mã trả về và số lần gửi tại biên HTTP. Giới hạn 32 theo từng hành trình kể cả lỗi và gửi sửa. Chế độ fake/replay tuyệt đối không ra mạng.
- **Quay lui** — Khôi phục CLI cũ để kiểm 3B. Đánh dấu kết quả sai metadata không đủ điều kiện sử dụng.

## Kiểm chứng

Lệnh tại `backend/` sau khi thêm tệp kiểm mới đầu tiên trong danh sách vào nền. Giữ nguyên kỳ vọng khi chạy lại.

```sh
python -m pytest -q tests/test_qwen_profiles.py tests/test_writing_language_benchmark.py tests/test_ollama_provider.py
```

- RED dự kiến — Yêu cầu 7B vẫn tạo 3B hoặc báo cáo sai model. Mô phỏng digest lệch, lần gọi 33, lỗi HTTP giữa chừng và phát lại nhầm schema.
- GREEN cần đạt — Đúng model thực trên từng bước, lần gửi lỗi vẫn tính. Từ chối sai digest trước sinh, chặn lần 33, đầu ra tách biệt và không ghi đè. Giữ cách chạy cũ và fixture #629. Không để phần đo đổi request.
- RED trên `ee005db` — 8 ca mới trượt, 36 ca cũ qua. Thiếu đối số model, thông tin model thực và chứng cứ tại HTTP. GREEN cùng lệnh — 44/44 qua gồm cả chặn lần 33, lỗi 503, timeout, thay model và sai schema.
- Đã kiểm `/api/tags` và `/api/version` cục bộ cho cả hai digest Q4_K_M, Ollama 0.40.19. `--mode fake --model qwen2.5:7b` và phát lại L1-vi-en cũ đều không gọi thật. Ghi rõ khi chỉ có tên schema cũ.
- Xem diff, SHA, kiểm tra và trạng thái squash trên PR. Chỉ đưa vào `dev` khi đủ review và CI áp dụng thành công.
